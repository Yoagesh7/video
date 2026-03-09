"""
Mini RAG – Web Interface
========================
A Gradio-based web UI for the Mini RAG pipeline.

Users can:
  1. Upload a PDF file
  2. Enter a search query
  3. Toggle pipeline options
  4. Run the pipeline
  5. View / download results (lecture script, audio, video, PPT)
  6. Browse generation history

Launch:
  python app.py
"""

import os
import json
import shutil
import tempfile
import time
from datetime import datetime
import gradio as gr

# ── Pipeline imports ──────────────────────────────────────────────────────
from mini_rag import (
    extract_text_from_pdf,
    split_into_chunks,
    retrieve_relevant_chunks,
    generate_lecture_script,
    text_to_speech,
    create_classroom_video,
    OUTPUT_DIR,
    SCRIPT_FILE,
    AUDIO_FILE,
    VIDEO_FILE,
)
import mini_rag  # to flip flag globals at runtime
from ppt_generator import generate_ppt, render_slide_images, pptx_to_slide_images

PPT_FILE = os.path.join(OUTPUT_DIR, "lecture.pptx")
SAMPLE_VIDEO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample1.mp4")

# ── History ───────────────────────────────────────────────────────────────
HISTORY_DIR = os.path.join(OUTPUT_DIR, "history")
HISTORY_FILE = os.path.join(OUTPUT_DIR, "history.json")


def _load_history() -> list:
    """Load history from JSON file."""
    if os.path.isfile(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    return []


def _save_history(history: list) -> None:
    """Save history to JSON file."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)


def _add_history_entry(pdf_name: str, query: str, script: str,
                       audio_path: str, video_path: str, ppt_path: str) -> str:
    """
    Copy output files into a timestamped history folder and append an entry.
    Returns the history entry id.
    """
    entry_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    entry_dir = os.path.join(HISTORY_DIR, entry_id)
    os.makedirs(entry_dir, exist_ok=True)

    # Copy files into history folder
    files = {}
    if audio_path and os.path.isfile(audio_path):
        dst = os.path.join(entry_dir, "lecture.wav")
        shutil.copy2(audio_path, dst)
        files["audio"] = dst
    if video_path and os.path.isfile(video_path):
        dst = os.path.join(entry_dir, "demo.mp4")
        shutil.copy2(video_path, dst)
        files["video"] = dst
    if ppt_path and os.path.isfile(ppt_path):
        dst = os.path.join(entry_dir, "lecture.pptx")
        shutil.copy2(ppt_path, dst)
        files["ppt"] = dst

    # Save script text
    script_dst = os.path.join(entry_dir, "script.txt")
    with open(script_dst, "w", encoding="utf-8") as f:
        f.write(script)
    files["script"] = script_dst

    entry = {
        "id": entry_id,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "pdf_name": pdf_name,
        "query": query,
        "script_preview": script[:150].replace("\n", " ") + ("…" if len(script) > 150 else ""),
        "files": files,
    }

    history = _load_history()
    history.insert(0, entry)  # newest first
    # Keep last 50 entries
    if len(history) > 50:
        # Remove old entry folders
        for old in history[50:]:
            old_dir = os.path.join(HISTORY_DIR, old["id"])
            if os.path.isdir(old_dir):
                shutil.rmtree(old_dir, ignore_errors=True)
        history = history[:50]
    _save_history(history)
    return entry_id


def _format_history_table() -> list:
    """Return history as a list of lists for the Dataframe component."""
    history = _load_history()
    rows = []
    for entry in history:
        has = []
        if entry.get("files", {}).get("audio"):
            has.append("🔊")
        if entry.get("files", {}).get("video"):
            has.append("🎬")
        if entry.get("files", {}).get("ppt"):
            has.append("📊")
        rows.append([
            entry["timestamp"],
            entry.get("pdf_name", "—"),
            entry.get("query", "—"),
            entry.get("script_preview", "")[:80],
            " ".join(has),
        ])
    return rows


def _load_history_entry(evt: gr.SelectData):
    """When a user clicks a history row, load its outputs."""
    history = _load_history()
    idx = evt.index[0]  # row index
    if idx < 0 or idx >= len(history):
        return None, None, None, None

    entry = history[idx]
    files = entry.get("files", {})

    # Script
    script = ""
    if files.get("script") and os.path.isfile(files["script"]):
        with open(files["script"], "r", encoding="utf-8") as f:
            script = f.read()

    audio = files.get("audio") if files.get("audio") and os.path.isfile(files.get("audio", "")) else None
    video = files.get("video") if files.get("video") and os.path.isfile(files.get("video", "")) else None
    ppt = files.get("ppt") if files.get("ppt") and os.path.isfile(files.get("ppt", "")) else None

    return script, audio, video, ppt


# ── Helper: run the full pipeline ─────────────────────────────────────────
def run_pipeline(
    pdf_file,
    query: str,
    use_llm: bool,
    use_vector: bool,
    use_talking_head: bool,
    generate_ppt_flag: bool,
    progress=gr.Progress(track_tqdm=True),
):
    """Execute the Mini RAG pipeline and return all outputs."""

    # ── Validate inputs ───────────────────────────────────────────────
    if pdf_file is None:
        raise gr.Error("Please upload a PDF file first.")
    if not query or not query.strip():
        query = "summary overview introduction"

    # ── Copy uploaded file to a stable path ───────────────────────────
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    pdf_path = os.path.join(OUTPUT_DIR, "uploaded.pdf")
    shutil.copy(pdf_file, pdf_path)
    pdf_name = os.path.basename(pdf_file)

    # ── Set global flags on the mini_rag module ───────────────────────
    mini_rag.USE_PHI3_LLM = use_llm       # Phi-3 via llama.cpp
    mini_rag.USE_LOCAL_LLM = True           # template fallback always available
    mini_rag.USE_VECTOR_RAG = use_vector
    mini_rag.USE_TALKING_HEAD = use_talking_head

    # ── Step 1: Extract ───────────────────────────────────────────────
    progress(0.05, desc="Extracting text from PDF …")
    text = extract_text_from_pdf(pdf_path)
    if not text.strip():
        raise gr.Error("Could not extract any text from the PDF.")

    # ── Step 2: Chunk ─────────────────────────────────────────────────
    progress(0.15, desc="Splitting into sentence chunks …")
    chunks = split_into_chunks(text)

    # ── Step 3: Retrieve ──────────────────────────────────────────────
    progress(0.25, desc="Retrieving relevant chunks …")
    relevant = retrieve_relevant_chunks(chunks, query)

    # ── Step 4: Generate script (use all chunks for full PDF content) ─
    progress(0.40, desc="Generating lecture script …")
    all_content = list(relevant)
    for c in chunks:
        if c not in all_content:
            all_content.append(c)
    script = generate_lecture_script(all_content, query)

    # ── Step 5: Text-to-speech ────────────────────────────────────────
    progress(0.50, desc="Converting to speech …")
    audio_path = text_to_speech(script)

    # ── Step 6: Generate PPT ──────────────────────────────────────────
    progress(0.55, desc="Generating PowerPoint …")
    ppt_path = generate_ppt(script, PPT_FILE)

    # ── Step 6b: Render PPT slides as images for video ────────────────
    progress(0.65, desc="Rendering slide images from PPT …")
    slide_images = pptx_to_slide_images(PPT_FILE, width=1280, height=720)
    if not slide_images:
        slide_images = render_slide_images(script, width=1280, height=720)

    # ── Step 7: Video (uses same PPT slides) ──────────────────────────
    progress(0.75, desc="Creating classroom video from PPT slides …")
    video_path = create_classroom_video(audio_path, script, slide_images=slide_images)

    # ── Save to history ───────────────────────────────────────────────
    progress(0.95, desc="Saving to history …")
    _add_history_entry(pdf_name, query, script, audio_path, video_path, ppt_path)

    progress(1.0, desc="Done!")

    return (
        script,                              # lecture script text
        audio_path if os.path.isfile(audio_path) else None,  # audio
        video_path if os.path.isfile(video_path) else None,  # video
        ppt_path   if ppt_path and os.path.isfile(ppt_path) else None,  # ppt download
    )


# ── CSS for a polished dark look ──────────────────────────────────────────
CUSTOM_CSS = """
#header-row { text-align: center; }
#run-btn   { font-size: 1.15rem; font-weight: 700; }
.history-table { cursor: pointer; }
"""


# ── Build the Gradio UI ──────────────────────────────────────────────────
def build_ui() -> gr.Blocks:
    with gr.Blocks(
        title="Mini RAG – PDF to Lecture",
    ) as app:

        # ── Header ────────────────────────────────────────────────────
        gr.Markdown(
            """
            # 🎓 Mini RAG – PDF to Lecture Generator
            Upload a **PDF**, enter a **topic / query**, and get a full
            lecture script, audio, video, and PowerPoint — all generated
            locally with no external APIs.
            """,
            elem_id="header-row",
        )

        with gr.Tabs() as main_tabs:
            # ═══════════════════════════════════════════════════════════
            #  TAB 1: GENERATOR
            # ═══════════════════════════════════════════════════════════
            with gr.Tab("🚀 Generator"):
                with gr.Row():
                    # ═══════════ LEFT COLUMN – Inputs ═════════════════
                    with gr.Column(scale=1):
                        gr.Markdown("### 📄 Input")

                        pdf_input = gr.File(
                            label="Upload PDF",
                            file_types=[".pdf"],
                            type="filepath",
                        )

                        query_input = gr.Textbox(
                            label="Search Query / Topic",
                            placeholder='e.g. "machine learning basics"',
                            lines=1,
                        )

                        gr.Markdown("### ⚙️ Options")

                        use_llm = gr.Checkbox(
                            label="Use Phi-3 LLM (real AI via llama.cpp)",
                            value=True,
                        )
                        use_vector = gr.Checkbox(
                            label="Use Vector RAG (TF-IDF retrieval)",
                            value=True,
                        )
                        use_talking_head = gr.Checkbox(
                            label="Use Talking-Head Animation",
                            value=True,
                        )
                        generate_ppt_flag = gr.Checkbox(
                            label="Generate PowerPoint Presentation",
                            value=True,
                        )

                        run_btn = gr.Button(
                            "🚀  Generate Lecture",
                            variant="primary",
                            elem_id="run-btn",
                        )

                    # ═══════════ RIGHT COLUMN – Outputs ══════════════
                    with gr.Column(scale=2):
                        gr.Markdown("### 📋 Results")

                        with gr.Tabs():
                            with gr.Tab("📝 Lecture Script"):
                                script_output = gr.Textbox(
                                    label="Generated Script",
                                    lines=18,
                                    interactive=False,
                                )

                            with gr.Tab("🔊 Audio"):
                                audio_output = gr.Audio(
                                    label="Lecture Audio",
                                    type="filepath",
                                )

                            with gr.Tab("🎬 Video"):
                                video_output = gr.Video(
                                    label="Classroom Video",
                                )

                            with gr.Tab("📊 PowerPoint"):
                                ppt_output = gr.File(
                                    label="Download .pptx",
                                )

            # ═══════════════════════════════════════════════════════════
            #  TAB 2: PROCESS VIDEO
            # ═══════════════════════════════════════════════════════════
            with gr.Tab("🎥 Process"):
                gr.Markdown(
                    "### 🎥 Process Demo Video\n"
                    "Watch how the Mini RAG pipeline works — from PDF upload to lecture generation."
                )
                if os.path.isfile(SAMPLE_VIDEO):
                    process_video = gr.Video(
                        label="Process Demo",
                        value=SAMPLE_VIDEO,
                        interactive=False,
                    )
                else:
                    gr.Markdown(
                        "⚠️ **sample1.mp4** not found in the project folder.\n\n"
                        "Place the video file at:\n"
                        f"`{SAMPLE_VIDEO}`"
                    )

            # ═══════════════════════════════════════════════════════════
            #  TAB 3: HISTORY
            # ═══════════════════════════════════════════════════════════
            with gr.Tab("📜 History"):
                gr.Markdown(
                    "### 📜 Generation History\n"
                    "Click any row to reload its results below."
                )

                refresh_btn = gr.Button("🔄  Refresh History", size="sm")

                history_table = gr.Dataframe(
                    headers=["Time", "PDF", "Query", "Script Preview", "Outputs"],
                    datatype=["str", "str", "str", "str", "str"],
                    value=_format_history_table,
                    interactive=False,
                    wrap=True,
                    elem_classes=["history-table"],
                )

                gr.Markdown("### 📋 Selected Entry")

                with gr.Tabs():
                    with gr.Tab("📝 Script"):
                        hist_script = gr.Textbox(
                            label="Lecture Script",
                            lines=14,
                            interactive=False,
                        )

                    with gr.Tab("🔊 Audio"):
                        hist_audio = gr.Audio(
                            label="Lecture Audio",
                            type="filepath",
                        )

                    with gr.Tab("🎬 Video"):
                        hist_video = gr.Video(
                            label="Classroom Video",
                        )

                    with gr.Tab("📊 PPT"):
                        hist_ppt = gr.File(
                            label="Download .pptx",
                        )

                # Wire history interactions
                refresh_btn.click(
                    fn=_format_history_table,
                    inputs=[],
                    outputs=[history_table],
                )

                history_table.select(
                    fn=_load_history_entry,
                    inputs=[],
                    outputs=[hist_script, hist_audio, hist_video, hist_ppt],
                )

        # ── Wire the generate button ─────────────────────────────────
        run_btn.click(
            fn=run_pipeline,
            inputs=[
                pdf_input,
                query_input,
                use_llm,
                use_vector,
                use_talking_head,
                generate_ppt_flag,
            ],
            outputs=[
                script_output,
                audio_output,
                video_output,
                ppt_output,
            ],
        )

        # ── Footer ────────────────────────────────────────────────────
        gr.Markdown(
            "<center style='color:gray;font-size:0.85rem;'>"
            "Mini RAG Prototype — pure Python, fully offline, no external APIs"
            "</center>"
        )

    return app


# ── Launch ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(HISTORY_DIR, exist_ok=True)
    app = build_ui()
    app.launch(
        share=False,
        inbrowser=True,
        server_name="127.0.0.1",
        server_port=7860,
        css=CUSTOM_CSS,
        theme=gr.themes.Soft(primary_hue="blue"),
    )
