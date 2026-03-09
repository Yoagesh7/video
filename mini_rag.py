"""
Mini RAG Prototype
==================
A lightweight Retrieval-Augmented Generation pipeline that:
  1. Extracts text from a PDF  (PyMuPDF)
  2. Splits text into sentence chunks
  3. Retrieves relevant chunks via TF-IDF vector embeddings (real RAG)
  4. Generates a structured lecture script  (Local LLM prototype)
  5. Converts the script to speech        (pyttsx3 -- fully offline)
  6. Creates a classroom-style demo video  (MoviePy + Pillow)

Outputs
-------
  lecture_script.txt   – generated lecture text
  lecture.wav          – synthesised audio
  demo.mp4             – final classroom video

Usage
-----
  python mini_rag.py sample.pdf "your search query"
"""

import os
import re
import sys
import textwrap

import fitz  # PyMuPDF
import pyttsx3
from moviepy import ImageClip, AudioFileClip
from PIL import Image, ImageDraw, ImageFont

# Local LLM prototype (pure Python -- no downloads, no external APIs)
from local_llm import generate_structured_lecture

# Vector database for embedding-based retrieval (pure Python)
from vector_db import build_and_search

# Talking-head animation module (pure Python + Pillow)
from talking_head import generate_frames, cleanup_frames


# ---------------------------------------------------------------------------
#  CONFIG
# ---------------------------------------------------------------------------
OUTPUT_DIR = "output"
SCRIPT_FILE = os.path.join(OUTPUT_DIR, "lecture_script.txt")
AUDIO_FILE = os.path.join(OUTPUT_DIR, "lecture.wav")
VIDEO_FILE = os.path.join(OUTPUT_DIR, "demo.mp4")
BG_IMAGE = os.path.join(OUTPUT_DIR, "_classroom_bg.png")
VECTOR_DB_FILE = os.path.join(OUTPUT_DIR, "vector_store.json")

# Target lecture length (words).  ~150 words ≈ 1 minute of speech.
TARGET_WORDS = 150

# LLM mode flag – set to False to force legacy keyword-stitch mode
USE_LOCAL_LLM = True

# Vector retrieval flag -- set to False to use legacy keyword matching
USE_VECTOR_RAG = True

# Talking-head animation flag -- set to False for static background video
USE_TALKING_HEAD = True

# Video settings
VIDEO_WIDTH = 1280
VIDEO_HEIGHT = 720
VIDEO_FPS = 24


# ---------------------------------------------------------------------------
#  STEP 1 – Extract text from PDF
# ---------------------------------------------------------------------------
def extract_text_from_pdf(pdf_path: str) -> str:
    """Read every page of the PDF and return the full text."""
    print(f"[1/6] Extracting text from '{pdf_path}' ...")
    doc = fitz.open(pdf_path)
    pages_text = []
    for page_num, page in enumerate(doc, start=1):
        text = page.get_text()
        if text.strip():
            pages_text.append(text)
        print(f"      Page {page_num}/{len(doc)} – {len(text)} chars")
    doc.close()
    full_text = "\n".join(pages_text)
    print(f"      Total extracted: {len(full_text)} characters\n")
    return full_text


# ---------------------------------------------------------------------------
#  STEP 2 – Split into sentence chunks
# ---------------------------------------------------------------------------
def split_into_chunks(text: str) -> list[str]:
    """Split text into sentence-level chunks (simple regex split)."""
    print("[2/6] Splitting text into sentence chunks ...")
    # Normalise whitespace
    text = re.sub(r"\s+", " ", text).strip()
    # Split on sentence-ending punctuation followed by a space
    sentences = re.split(r"(?<=[.!?])\s+", text)
    # Drop very short fragments (< 20 chars) that are likely noise
    chunks = [s.strip() for s in sentences if len(s.strip()) >= 20]
    print(f"      {len(chunks)} usable chunks created\n")
    return chunks


# ---------------------------------------------------------------------------
#  STEP 3 -- Vector-based RAG retrieval (TF-IDF embeddings + cosine similarity)
# ---------------------------------------------------------------------------
def _legacy_retrieve(chunks: list[str], query: str, top_k: int = 10) -> list[str]:
    """Old keyword-overlap retrieval kept as fallback."""
    query_tokens = set(re.findall(r"\w+", query.lower()))
    scored: list[tuple[float, str]] = []
    for chunk in chunks:
        chunk_tokens = set(re.findall(r"\w+", chunk.lower()))
        if not chunk_tokens:
            continue
        overlap = len(query_tokens & chunk_tokens)
        score = overlap / len(query_tokens) if query_tokens else 0
        if score > 0:
            scored.append((score, chunk))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [chunk for _, chunk in scored[:top_k]]


def retrieve_relevant_chunks(
    chunks: list[str], query: str, top_k: int = 10
) -> list[str]:
    """
    Retrieve the most relevant chunks using vector embeddings.

    When USE_VECTOR_RAG is True (default):
      -> Embeds all chunks as TF-IDF vectors
      -> Stores in VectorStore (in-memory vector DB)
      -> Finds top_k via cosine similarity
      -> Saves vector DB to JSON for inspection

    Falls back to legacy keyword matching if any error occurs.
    """
    print(f"[3/6] Retrieving chunks relevant to query: '{query}' ...")

    if USE_VECTOR_RAG:
        try:
            relevant, store, vectorizer = build_and_search(chunks, query, top_k)
            print(f"      [VectorDB] Vocabulary size: {vectorizer.get_vocab_size()} words")
            print(f"      [VectorDB] Chunks indexed: {store.count()}")
            print(f"      [VectorDB] Top matches: {len(relevant)}")

            # Show top terms from query embedding for transparency
            qvec = vectorizer.transform(query)
            top_terms = vectorizer.get_top_terms(qvec, top_n=5)
            print(f"      [VectorDB] Query key terms: {', '.join(top_terms)}")

            # Save vector store to disk for inspection
            try:
                store.save(VECTOR_DB_FILE)
                print(f"      [VectorDB] Saved to '{VECTOR_DB_FILE}'")
            except Exception:
                pass  # non-critical

            print()
            return relevant

        except Exception as exc:
            print(f"      [WARNING] Vector retrieval failed ({exc}); using legacy fallback.")

    # Fallback to keyword matching
    print("      Falling back to legacy keyword matching ...")
    top_chunks = _legacy_retrieve(chunks, query, top_k)
    print(f"      Found {len(top_chunks)} matching chunks\n")
    return top_chunks


# ---------------------------------------------------------------------------
#  STEP 4 – Generate a short lecture script
# ---------------------------------------------------------------------------
def _legacy_lecture_script(relevant_chunks: list[str], query: str) -> str:
    """
    Original keyword-stitch method kept as fallback.
    Called automatically if the LLM generator encounters an error.
    """
    intro = (
        f"Welcome to today's mini lecture. "
        f"We will explore the topic of '{query}'. "
        f"Here are the key points extracted from the document.\n\n"
    )
    outro = (
        "\n\nThat wraps up our quick overview. "
        "Thank you for listening, and feel free to explore the full document "
        "for more details."
    )
    body_parts: list[str] = []
    word_count = len(intro.split()) + len(outro.split())
    for chunk in relevant_chunks:
        chunk_words = len(chunk.split())
        if word_count + chunk_words > TARGET_WORDS:
            break
        body_parts.append(chunk)
        word_count += chunk_words
    if not body_parts and relevant_chunks:
        body_parts.append(relevant_chunks[0])
    return intro + " ".join(body_parts) + outro


def generate_lecture_script(relevant_chunks: list[str], query: str) -> str:
    """
    Generate a structured ~1-minute lecture script from retrieved chunks.

    When USE_LOCAL_LLM is True (default):
      → Calls the local_llm prototype which produces a proper structured
        lecture: Introduction → Key Points → Conclusion

    Falls back automatically to the legacy keyword-stitch method if
    any error occurs (so the pipeline never breaks).
    """
    print("[4/6] Generating lecture script (Local LLM Prototype) ...")

    script = None

    if USE_LOCAL_LLM:
        try:
            script = generate_structured_lecture(relevant_chunks, query)
            print(f"      [LLM] Structured lecture generated ({len(script.split())} words)")
        except Exception as exc:  # noqa: BLE001
            print(f"      [WARNING] LLM generation failed ({exc}); using legacy fallback.")

    if script is None:
        print("      Falling back to legacy keyword-stitch method ...")
        script = _legacy_lecture_script(relevant_chunks, query)

    # Save to file
    with open(SCRIPT_FILE, "w", encoding="utf-8") as f:
        f.write(script)
    print(f"      Script saved to '{SCRIPT_FILE}'\n")
    return script


# ---------------------------------------------------------------------------
#  STEP 5 – Text-to-Speech (offline via pyttsx3)
# ---------------------------------------------------------------------------
def _clean_script_for_tts(script: str) -> str:
    """
    Clean the lecture script so the TTS engine doesn't produce noise / squeals.

    Removes:
      - Section separators (═══, ───, ===, ---)
      - Section headers (INTRODUCTION, KEY POINTS, CONCLUSION, etc.)
      - Bullet symbols (●, •, ▸, ■)
      - Formatting characters like * at the start of lines
      - Multiple blank lines
    """
    # Remove long separator lines
    text = re.sub(r"[═─=\-]{3,}", "", script)
    # Remove section headers (all-caps words followed by nothing useful)
    text = re.sub(
        r"^\s*(TOPIC|KEY CONCEPTS|INTRODUCTION|KEY POINTS|CONCLUSION)\s*:?.*$",
        "", text, flags=re.MULTILINE,
    )
    # Remove bullet chars and leading asterisks
    text = re.sub(r"[●•▸■]", "", text)
    text = re.sub(r"^\s*[\*\-]\s+", "", text, flags=re.MULTILINE)
    # Remove any remaining non-ASCII symbols that TTS may choke on
    text = re.sub(r"[^\x00-\x7F]+", " ", text)
    # Collapse multiple whitespace / blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip()


def text_to_speech(script: str) -> str:
    """Convert the lecture script to a WAV file using pyttsx3."""
    print(f"[5/6] Converting script to speech -> '{AUDIO_FILE}' ...")

    # Clean script to remove special characters that cause TTS noise
    clean_text = _clean_script_for_tts(script)

    engine = pyttsx3.init()

    # Use a slower, clearer rate for lecture style
    engine.setProperty("rate", 145)

    # Keep volume slightly below max to prevent clipping / distortion
    engine.setProperty("volume", 0.85)

    # Try to pick a high-quality voice
    voices = engine.getProperty("voices")
    if voices:
        # Prefer a voice whose name contains 'Zira' or 'David' (Windows)
        chosen = voices[0]
        for v in voices:
            if "zira" in v.name.lower() or "david" in v.name.lower():
                chosen = v
                break
        engine.setProperty("voice", chosen.id)

    engine.save_to_file(clean_text, AUDIO_FILE)
    engine.runAndWait()
    engine.stop()
    print(f"      Audio saved ({os.path.getsize(AUDIO_FILE)} bytes)\n")
    return AUDIO_FILE


# ---------------------------------------------------------------------------
#  STEP 6 -- Create classroom video (MoviePy + Pillow)
# ---------------------------------------------------------------------------
def _generate_classroom_background(script: str) -> str:
    """Create a static chalkboard background (legacy/fallback method)."""
    img = Image.new("RGB", (VIDEO_WIDTH, VIDEO_HEIGHT), color=(34, 85, 34))
    draw = ImageDraw.Draw(img)
    border = 18
    draw.rectangle(
        [border, border, VIDEO_WIDTH - border, VIDEO_HEIGHT - border],
        outline=(160, 130, 90), width=6,
    )
    try:
        title_font = ImageFont.truetype("arial.ttf", 38)
        body_font = ImageFont.truetype("arial.ttf", 22)
    except OSError:
        title_font = ImageFont.load_default()
        body_font = ImageFont.load_default()
    draw.text((60, 40), "Mini RAG -- Lecture", fill=(255, 255, 255), font=title_font)
    draw.line([(60, 95), (VIDEO_WIDTH - 60, 95)], fill=(200, 200, 200), width=2)
    preview = script[:500] + (" ..." if len(script) > 500 else "")
    wrapped = textwrap.fill(preview, width=75)
    draw.text((60, 115), wrapped, fill=(230, 230, 200), font=body_font)
    draw.text(
        (60, VIDEO_HEIGHT - 55), "Generated by Mini RAG Prototype",
        fill=(180, 180, 140), font=body_font,
    )
    img.save(BG_IMAGE)
    return BG_IMAGE


def _legacy_static_video(audio_path: str, script: str) -> str:
    """Old static-image video method, kept as fallback."""
    bg_path = _generate_classroom_background(script)
    audio_clip = AudioFileClip(audio_path)
    image_clip = ImageClip(bg_path, duration=audio_clip.duration).with_audio(audio_clip)
    image_clip.write_videofile(
        VIDEO_FILE, fps=VIDEO_FPS, codec="libx264",
        audio_codec="aac", logger="bar",
    )
    audio_clip.close()
    return VIDEO_FILE


def create_classroom_video(audio_path: str, script: str,
                           slide_images: list = None) -> str:
    """
    Create the lecture video.

    If slide_images are provided (from the PPT), each slide is shown for
    an equal portion of the audio duration — so the video IS the PPT.

    Otherwise falls back to talking-head or static image.
    """
    print(f"[6/6] Creating classroom video -> '{VIDEO_FILE}' ...")

    audio_clip = AudioFileClip(audio_path)
    duration = audio_clip.duration
    print(f"      Audio duration: {duration:.1f}s")

    # ── Preferred: use PPT slide images as the video ──────────────────
    if slide_images and len(slide_images) > 0:
        try:
            from moviepy import ImageClip as MpImageClip, concatenate_videoclips
            print(f"      Using {len(slide_images)} PPT slide images for video ...")

            time_per_slide = duration / len(slide_images)
            clips = []
            for img_path in slide_images:
                clip = MpImageClip(img_path, duration=time_per_slide)
                clip = clip.resized((VIDEO_WIDTH, VIDEO_HEIGHT))
                clips.append(clip)

            video_clip = concatenate_videoclips(clips, method="compose")
            video_clip = video_clip.with_audio(audio_clip)

            video_clip.write_videofile(
                VIDEO_FILE,
                fps=VIDEO_FPS,
                codec="libx264",
                audio_codec="aac",
                logger="bar",
            )
            audio_clip.close()
            print(f"      [PPT Video] Saved ({os.path.getsize(VIDEO_FILE)} bytes)\n")
            return VIDEO_FILE
        except Exception as exc:
            print(f"      [WARNING] PPT slide video failed ({exc}); trying fallback ...")

    if USE_TALKING_HEAD:
        try:
            # Generate animated frames
            frame_paths = generate_frames(
                VIDEO_WIDTH, VIDEO_HEIGHT, script,
                duration, fps=VIDEO_FPS, output_dir=OUTPUT_DIR,
            )

            # Build video from frames using ImageSequenceClip
            from moviepy import ImageSequenceClip
            video_clip = ImageSequenceClip(frame_paths, fps=VIDEO_FPS)
            video_clip = video_clip.with_audio(audio_clip)

            video_clip.write_videofile(
                VIDEO_FILE,
                fps=VIDEO_FPS,
                codec="libx264",
                audio_codec="aac",
                logger="bar",
            )

            audio_clip.close()
            cleanup_frames(OUTPUT_DIR)
            print(f"      [TalkingHead] Video saved ({os.path.getsize(VIDEO_FILE)} bytes)\n")
            return VIDEO_FILE

        except Exception as exc:
            print(f"      [WARNING] Talking-head failed ({exc}); using static fallback.")
            audio_clip.close()

    # Fallback to static video
    print("      Falling back to static background video ...")
    result = _legacy_static_video(audio_path, script)
    print(f"      Video saved ({os.path.getsize(VIDEO_FILE)} bytes)\n")
    return result


# ---------------------------------------------------------------------------
#  MAIN PIPELINE
# ---------------------------------------------------------------------------
def main():
    if len(sys.argv) < 2:
        print("Usage:  python mini_rag.py <pdf_file> [search_query]")
        print('Example: python mini_rag.py sample.pdf "machine learning"')
        sys.exit(1)

    pdf_path = sys.argv[1]
    query = sys.argv[2] if len(sys.argv) > 2 else "summary overview introduction"

    if not os.path.isfile(pdf_path):
        print(f"Error: PDF file not found – '{pdf_path}'")
        sys.exit(1)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("=" * 60)
    print("  Mini RAG Prototype – Pipeline Start")
    print("=" * 60 + "\n")

    # Pipeline
    text = extract_text_from_pdf(pdf_path)
    chunks = split_into_chunks(text)
    relevant = retrieve_relevant_chunks(chunks, query)
    script = generate_lecture_script(relevant, query)
    audio_path = text_to_speech(script)
    video_path = create_classroom_video(audio_path, script)

    print("=" * 60)
    print("  Pipeline Complete!")
    print("=" * 60)
    print(f"  Lecture script : {SCRIPT_FILE}")
    print(f"  Audio file     : {AUDIO_FILE}")
    print(f"  Video file     : {VIDEO_FILE}")
    print("=" * 60)


if __name__ == "__main__":
    main()
