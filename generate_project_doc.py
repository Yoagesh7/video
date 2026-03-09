"""
generate_project_doc.py
=======================
Generates a comprehensive PDF documentation for the Mini RAG project.
Uses only the built-in reportlab-free approach via FPDF2.
"""

import os
import subprocess
import sys

# Ensure fpdf2 is installed
try:
    from fpdf import FPDF
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "fpdf2"])
    from fpdf import FPDF


OUTPUT_PATH = os.path.join("output", "Mini_RAG_Project_Documentation.pdf")


class ProjectDoc(FPDF):
    """Custom PDF with headers, footers, and styling."""

    def header(self):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(0, 130, 60)
        self.cell(0, 6, "Mini RAG - PDF to Lecture Generator | Project Documentation", align="R")
        self.ln(3)
        self.set_draw_color(0, 130, 60)
        self.set_line_width(0.5)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(6)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"SNS Institutions  |  Mini RAG Documentation  |  Page {self.page_no()}/{{nb}}", align="C")

    def chapter_title(self, num, title):
        self.set_font("Helvetica", "B", 18)
        self.set_text_color(0, 100, 50)
        self.cell(0, 12, f"{num}. {title}", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(240, 150, 20)
        self.set_line_width(0.8)
        self.line(10, self.get_y(), 100, self.get_y())
        self.ln(6)

    def section_title(self, title):
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(40, 50, 65)
        self.cell(0, 9, title, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def sub_section(self, title):
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(60, 70, 85)
        self.cell(0, 8, title, new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

    def body_text(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 5.5, text)
        self.ln(3)

    def bullet(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 30, 30)
        x = self.get_x()
        self.cell(8, 5.5, "-")
        self.multi_cell(0, 5.5, text)
        self.ln(1)

    def code_block(self, code):
        self.set_font("Courier", "", 8.5)
        self.set_fill_color(245, 245, 250)
        self.set_text_color(50, 50, 50)
        self.multi_cell(0, 4.5, code, fill=True)
        self.ln(3)

    def table_row(self, cols, widths, bold=False, fill=False):
        style = "B" if bold else ""
        if fill:
            self.set_fill_color(230, 240, 235)
        self.set_font("Helvetica", style, 9)
        self.set_text_color(30, 30, 30)
        for i, col in enumerate(cols):
            self.cell(widths[i], 7, col, border=1, fill=fill)
        self.ln()


def build_pdf():
    pdf = ProjectDoc()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)

    # ================================================================
    # COVER PAGE
    # ================================================================
    pdf.add_page()
    pdf.ln(40)
    pdf.set_font("Helvetica", "B", 36)
    pdf.set_text_color(0, 130, 60)
    pdf.cell(0, 18, "Mini RAG", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 18)
    pdf.set_text_color(60, 70, 85)
    pdf.cell(0, 10, "PDF to Lecture Generator", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)
    pdf.set_draw_color(240, 150, 20)
    pdf.set_line_width(1)
    pdf.line(60, pdf.get_y(), 150, pdf.get_y())
    pdf.ln(10)
    pdf.set_font("Helvetica", "", 13)
    pdf.set_text_color(90, 100, 110)
    pdf.cell(0, 8, "Complete Project Documentation", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "Architecture, Backend Logic, Frameworks & Implementation", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(20)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 7, "Institution: SNS Institutions", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 7, "Technology: Python 3.12 | Fully Offline | No External APIs", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 7, "Date: March 2026", align="C", new_x="LMARGIN", new_y="NEXT")

    # ================================================================
    # TABLE OF CONTENTS
    # ================================================================
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(0, 100, 50)
    pdf.cell(0, 14, "Table of Contents", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    toc = [
        ("1", "Project Overview", "3"),
        ("2", "System Architecture", "4"),
        ("3", "Technology Stack & Frameworks", "5"),
        ("4", "Pipeline Stages (Backend Logic)", "7"),
        ("  4.1", "Stage 1: PDF Text Extraction", "7"),
        ("  4.2", "Stage 2: Sentence Chunking", "7"),
        ("  4.3", "Stage 3: Vector RAG Retrieval (TF-IDF)", "8"),
        ("  4.4", "Stage 4: Lecture Script Generation (LLM)", "9"),
        ("  4.5", "Stage 5: Text-to-Speech (TTS)", "10"),
        ("  4.6", "Stage 6: PowerPoint Generation", "11"),
        ("  4.7", "Stage 7: Video Generation", "12"),
        ("5", "Module Reference", "13"),
        ("6", "Web Interface (Gradio UI)", "15"),
        ("7", "Data Flow Diagram", "16"),
        ("8", "File & Directory Structure", "17"),
        ("9", "Configuration & Parameters", "18"),
        ("10", "Dependencies & Requirements", "19"),
        ("11", "How to Run", "20"),
        ("12", "Key Algorithms Explained", "21"),
        ("13", "Future Enhancements", "22"),
    ]

    for num, title, page in toc:
        pdf.set_font("Helvetica", "B" if not num.startswith(" ") else "", 11)
        pdf.set_text_color(30, 30, 30)
        dots = "." * (70 - len(num) - len(title))
        pdf.cell(0, 7, f"  {num}   {title}  {dots}  {page}", new_x="LMARGIN", new_y="NEXT")

    # ================================================================
    # 1. PROJECT OVERVIEW
    # ================================================================
    pdf.add_page()
    pdf.chapter_title("1", "Project Overview")

    pdf.body_text(
        "Mini RAG (Retrieval-Augmented Generation) is a fully offline, end-to-end pipeline "
        "that transforms PDF documents into complete lecture packages. Given any PDF and a "
        "search query, the system produces:\n\n"
        "  - A structured lecture script (~900 words, ~5 minutes)\n"
        "  - Natural-sounding speech audio (WAV)\n"
        "  - A branded video with synced PPT slides (MP4, 1280x720)\n"
        "  - A downloadable PowerPoint presentation (.pptx)\n\n"
        "The entire system runs locally on a single machine with no internet connection, "
        "no cloud APIs, and no paid services. It uses the Phi-3-mini LLM (quantized GGUF) "
        "for real AI text generation via llama.cpp."
    )

    pdf.section_title("Key Features")
    features = [
        "Real AI Generation: Phi-3-mini-4k-instruct (Q4 quantized, 2.3GB) via llama-cpp-python",
        "Vector RAG: TF-IDF embeddings with cosine similarity for context retrieval",
        "Offline TTS: pyttsx3 for system-native speech synthesis at ~135 WPM",
        "Branded PPT: White theme with SNS Institutions green/orange branding + logo",
        "Fast Video: Static slide-clip concatenation (30-60s vs 16min frame-by-frame)",
        "Web UI: Gradio-based interface with history tracking",
        "Generation History: Auto-saves all outputs with click-to-reload functionality",
        "Multi-mode Fallback: Phi-3 -> Template LLM -> Keyword-stitch (3 fallback levels)",
    ]
    for f in features:
        pdf.bullet(f)

    # ================================================================
    # 2. SYSTEM ARCHITECTURE
    # ================================================================
    pdf.add_page()
    pdf.chapter_title("2", "System Architecture")

    pdf.body_text(
        "The system follows a linear 7-stage pipeline architecture with a web interface "
        "layer on top. Each stage is encapsulated in its own Python module, making the "
        "system modular and easy to extend."
    )

    pdf.section_title("High-Level Architecture")
    pdf.code_block(
        "                    +--------------------+\n"
        "                    |   Gradio Web UI    |  (app.py)\n"
        "                    |   Port 7860        |\n"
        "                    +--------+-----------+\n"
        "                             |\n"
        "                    +--------v-----------+\n"
        "                    |  Pipeline Engine   |  (mini_rag.py)\n"
        "                    |  Orchestrates all  |\n"
        "                    |  7 stages          |\n"
        "                    +--------+-----------+\n"
        "                             |\n"
        "         +------+------+-----+------+------+------+\n"
        "         |      |      |     |      |      |      |\n"
        "         v      v      v     v      v      v      v\n"
        "       PDF   Chunk  Vector  LLM    TTS    PPT   Video\n"
        "       Ext.  Split  RAG    Gen.   Audio   Gen.   Gen.\n"
        "       fitz  regex  TF-IDF Phi-3  pyttsx3 pptx   MoviePy\n"
        "                    cosine llama         Pillow  Pillow\n"
    )

    pdf.section_title("Module Dependency Graph")
    pdf.code_block(
        "  app.py\n"
        "    |-- mini_rag.py  (pipeline orchestrator)\n"
        "    |     |-- local_llm.py      (Phi-3 + template generation)\n"
        "    |     |-- vector_db.py      (TF-IDF vectorizer + vector store)\n"
        "    |     |-- talking_head.py   (avatar animation, fallback mode)\n"
        "    |     |-- ppt_generator.py  (PPT + Pillow slide images)\n"
        "    |-- ppt_generator.py        (also imported directly by app.py)\n"
    )

    # ================================================================
    # 3. TECHNOLOGY STACK
    # ================================================================
    pdf.add_page()
    pdf.chapter_title("3", "Technology Stack & Frameworks")

    pdf.section_title("Core Language")
    pdf.body_text("Python 3.12 on Windows. The entire project is pure Python with no compiled extensions except llama-cpp-python (C++ backend for LLM inference).")

    pdf.section_title("Frameworks & Libraries")

    widths = [40, 25, 125]
    pdf.table_row(["Library", "Version", "Purpose"], widths, bold=True, fill=True)
    libs = [
        ["PyMuPDF (fitz)", ">=1.23", "PDF text extraction - reads every page and returns plain text. Fast C-based PDF parser."],
        ["pyttsx3", ">=2.90", "Offline text-to-speech using the OS speech engine (SAPI5 on Windows). No internet needed."],
        ["MoviePy", ">=1.0.3", "Video creation - concatenates ImageClips with audio. Uses FFmpeg under the hood."],
        ["Pillow (PIL)", ">=10.0", "Image processing - renders PPT slides as images for video, draws text, logos, shapes."],
        ["python-pptx", ">=0.6.21", "PowerPoint file generation - creates .pptx files with slides, text boxes, shapes, images."],
        ["Gradio", ">=6.0", "Web UI framework - provides file upload, checkboxes, tabs, progress bars, data tables."],
        ["llama-cpp-python", ">=0.3.0", "Python bindings for llama.cpp - loads and runs GGUF quantized LLMs locally on CPU/GPU."],
        ["fpdf2", "latest", "PDF generation for this documentation (lightweight alternative to reportlab)."],
    ]
    for lib in libs:
        pdf.table_row(lib, widths)

    pdf.ln(5)
    pdf.section_title("LLM Model")
    pdf.body_text(
        "Model: Phi-3-mini-4k-instruct (Q4 quantized GGUF)\n"
        "Size: ~2.3 GB on disk\n"
        "Context Window: 4096 tokens\n"
        "Quantization: Q4_K_M (4-bit, medium quality)\n"
        "Inference: CPU-only (n_gpu_layers=0), 4 threads\n"
        "Location: E:\\llama_cpp\\Phi-3-mini-4k-instruct-q4.gguf\n\n"
        "Phi-3-mini is Microsoft's compact language model designed for on-device inference. "
        "The Q4 quantization reduces the model from ~7GB (FP16) to ~2.3GB while maintaining "
        "good text quality. The model is loaded once as a singleton and reused across requests."
    )

    pdf.section_title("No External APIs")
    pdf.body_text(
        "The entire system operates without any internet connection:\n"
        "  - LLM: Local GGUF model via llama.cpp (no OpenAI, no cloud)\n"
        "  - TTS: OS-native speech engine via pyttsx3 (no Google TTS)\n"
        "  - Embeddings: Custom TF-IDF vectorizer (no sentence-transformers)\n"
        "  - Video: FFmpeg via MoviePy (bundled, no streaming)\n"
        "  - UI: Gradio runs on localhost:7860"
    )

    # ================================================================
    # 4. PIPELINE STAGES
    # ================================================================
    pdf.add_page()
    pdf.chapter_title("4", "Pipeline Stages (Backend Logic)")

    pdf.body_text(
        "The pipeline consists of 7 sequential stages. Each stage receives the output of "
        "the previous stage and produces input for the next. The pipeline is orchestrated "
        "by mini_rag.py and exposed through the Gradio web interface in app.py."
    )

    # --- 4.1 PDF Extraction ---
    pdf.section_title("4.1  Stage 1: PDF Text Extraction")
    pdf.body_text(
        "Module: mini_rag.py -> extract_text_from_pdf()\n"
        "Library: PyMuPDF (imported as fitz)\n\n"
        "Process:\n"
        "  1. Open PDF file using fitz.open()\n"
        "  2. Iterate through every page\n"
        "  3. Call page.get_text() to extract raw text\n"
        "  4. Skip pages with no text content\n"
        "  5. Join all pages with newline separators\n"
        "  6. Return the complete text string\n\n"
        "PyMuPDF is a fast C-based PDF parser that handles most PDF layouts including "
        "multi-column text, embedded fonts, and scanned PDFs with text layers. "
        "It extracts ~50 pages per second on modern hardware."
    )

    # --- 4.2 Chunking ---
    pdf.section_title("4.2  Stage 2: Sentence Chunking")
    pdf.body_text(
        "Module: mini_rag.py -> split_into_chunks()\n\n"
        "Process:\n"
        "  1. Normalize all whitespace to single spaces\n"
        "  2. Split on sentence-ending punctuation (. ! ?) followed by whitespace\n"
        "  3. Filter out fragments shorter than 20 characters\n"
        "  4. Return list of clean sentence chunks\n\n"
        "Algorithm: Uses regex pattern (?<=[.!?])\\s+ which splits AFTER sentence-ending "
        "punctuation. This preserves the punctuation with the sentence it belongs to. "
        "The 20-character minimum filter removes noise like page numbers, headers, and "
        "abbreviated references."
    )

    pdf.code_block(
        "# Regex split pattern:\n"
        "sentences = re.split(r'(?<=[.!?])\\s+', text)\n"
        "chunks = [s for s in sentences if len(s.strip()) >= 20]"
    )

    # --- 4.3 Vector RAG ---
    pdf.add_page()
    pdf.section_title("4.3  Stage 3: Vector RAG Retrieval")
    pdf.body_text(
        "Module: vector_db.py -> build_and_search()\n"
        "This is the core RAG (Retrieval-Augmented Generation) component.\n\n"
        "The system implements a complete vector database from scratch in pure Python "
        "with no numpy or scikit-learn dependencies."
    )

    pdf.sub_section("TF-IDF Vectorizer (vector_db.py)")
    pdf.body_text(
        "TF-IDF (Term Frequency - Inverse Document Frequency) converts text into "
        "numerical vectors that capture word importance.\n\n"
        "  TF(word, doc) = count(word in doc) / total_words_in_doc\n"
        "  IDF(word) = log((N + 1) / (docs_containing_word + 1)) + 1\n"
        "  TF-IDF = TF x IDF\n\n"
        "Words that appear frequently in ONE document but rarely across ALL documents "
        "get high scores. Common words like 'the', 'is', 'and' are filtered by a "
        "stop-word list of ~90 words.\n\n"
        "The vectorizer:\n"
        "  1. fit(): Scans all chunks to build vocabulary + IDF weights\n"
        "  2. transform(): Converts any text to a sparse TF-IDF vector\n"
        "  3. Vectors are stored as dict[int, float] (sparse format - memory efficient)"
    )

    pdf.sub_section("Cosine Similarity")
    pdf.body_text(
        "Measures angular distance between two vectors:\n\n"
        "  cos(A, B) = dot(A, B) / (||A|| x ||B||)\n\n"
        "  = 1.0 when vectors point in the same direction (identical content)\n"
        "  = 0.0 when vectors are perpendicular (unrelated content)\n\n"
        "Only shared dimensions (words present in both texts) contribute to the dot "
        "product, making it efficient for sparse vectors."
    )

    pdf.sub_section("VectorStore (In-Memory Vector Database)")
    pdf.body_text(
        "A simple but complete vector database implementation:\n"
        "  - add(): Store chunks with their embedding vectors\n"
        "  - search(): Find top-K most similar chunks to a query vector\n"
        "  - save()/load(): Persist to/from JSON files\n"
        "  - count()/stats(): Database metrics\n\n"
        "Default top_k = 25 (retrieves 25 most relevant chunks as context for the LLM)."
    )

    # --- 4.4 LLM Generation ---
    pdf.add_page()
    pdf.section_title("4.4  Stage 4: Lecture Script Generation")
    pdf.body_text(
        "Module: local_llm.py\n"
        "This stage converts retrieved context chunks into a structured lecture script. "
        "Three generation modes are available with automatic fallback."
    )

    pdf.sub_section("Mode 1: Phi-3 LLM (Primary)")
    pdf.body_text(
        "Function: generate_phi3_lecture()\n\n"
        "Uses the Phi-3-mini-4k-instruct model via llama-cpp-python:\n"
        "  1. Load model (lazy singleton - only loads once per session)\n"
        "  2. Build context string from retrieved chunks (up to 4000 chars)\n"
        "  3. Construct Phi-3 chat prompt with <|system|>, <|user|>, <|assistant|> tags\n"
        "  4. System prompt instructs: ~900-1000 words, structured format, 4 key points\n"
        "  5. Generate with: max_tokens=2200, temperature=0.7, top_p=0.9\n"
        "  6. Stop tokens: <|end|>, <|user|>\n\n"
        "Output format:\n"
        "  === LECTURE SCRIPT ===\n"
        "  Topic: <title>\n"
        "  Key Concepts: <keywords>\n"
        "  --- INTRODUCTION --- (5-6 sentences)\n"
        "  --- KEY POINTS ---   (4 bullet points, 4-5 sentences each)\n"
        "  --- CONCLUSION ---   (4-5 sentences)"
    )

    pdf.sub_section("Mode 2: Template LLM (Fallback)")
    pdf.body_text(
        "Function: generate_structured_lecture()\n\n"
        "Deterministic generation using keyword extraction + sentence scoring:\n"
        "  1. Extract top 12 keywords using TF-IDF scoring\n"
        "  2. Score all sentences by: keyword density (60%), length (30%), position (10%)\n"
        "  3. Select best 20 non-duplicate sentences\n"
        "  4. Assemble intro (templates + top 3 sentences)\n"
        "  5. Build up to 10 key points with transition phrases\n"
        "  6. Create conclusion from templates + remaining sentences\n\n"
        "This mode requires no model file and always produces coherent output."
    )

    pdf.sub_section("Mode 3: Keyword-Stitch (Last Resort)")
    pdf.body_text(
        "Function: _legacy_lecture_script()\n\n"
        "Simplest fallback - concatenates retrieved chunks with intro/outro templates. "
        "Used only if both Phi-3 and template mode fail."
    )

    # --- 4.5 TTS ---
    pdf.add_page()
    pdf.section_title("4.5  Stage 5: Text-to-Speech (TTS)")
    pdf.body_text(
        "Module: mini_rag.py -> text_to_speech()\n"
        "Library: pyttsx3 (uses Windows SAPI5 engine)\n\n"
        "Process:\n"
        "  1. Clean script via _clean_script_for_speech():\n"
        "     - Remove decoration lines (===, ---, etc.)\n"
        "     - Remove section headers (INTRODUCTION, KEY POINTS, etc.)\n"
        "     - Remove meta labels (Topic:, Key Concepts:, etc.)\n"
        "     - Remove bullet markers (*, -, bullet characters)\n"
        "     - Collapse whitespace\n"
        "  2. Initialize pyttsx3 engine\n"
        "  3. Set speech rate to ~135 WPM (rate - 65, minimum 110)\n"
        "  4. Select first available system voice\n"
        "  5. Save to WAV file\n\n"
        "The cleaning step is critical - without it, the TTS engine would read "
        "decoration characters aloud (e.g., 'equals equals equals' for ===).\n\n"
        "At ~135 WPM, a 900-word script produces approximately 5 minutes of audio."
    )

    # --- 4.6 PPT Generation ---
    pdf.section_title("4.6  Stage 6: PowerPoint Generation")
    pdf.body_text(
        "Module: ppt_generator.py\n"
        "Libraries: python-pptx (for .pptx files), Pillow (for video slide images)\n\n"
        "This module has TWO output paths that run in parallel:"
    )

    pdf.sub_section("Path A: PowerPoint File (.pptx)")
    pdf.body_text(
        "Function: generate_ppt()\n\n"
        "Creates a downloadable .pptx with python-pptx:\n"
        "  1. Title Slide - topic + subtitle + SNS logo\n"
        "  2. Overview Slide - table of contents with extracted headings\n"
        "  3. Introduction Slide - opening content\n"
        "  4. Key Point Slides (max 4) - heading + body content\n"
        "  5. Summary Slide - bullet recap of key point headings\n"
        "  6. Conclusion Slide - closing remarks\n"
        "  7. Thank You Slide - SNS branding\n\n"
        "Design: White background, SNS green (#00A046) and orange (#F09614) accents, "
        "Calibri font, 16:9 widescreen (10x7.5 inches), max 10 slides total."
    )

    pdf.sub_section("Path B: Pillow Slide Images (for Video)")
    pdf.body_text(
        "Function: render_slide_images()\n\n"
        "Renders identical slide layouts as Pillow Image objects (1280x720 pixels). "
        "These are used as full-screen backgrounds in the video.\n\n"
        "Key rendering features:\n"
        "  - Dynamic text measurement using font.getbbox() for precise positioning\n"
        "  - Auto-wrapping with _calc_wrap_width() based on actual font metrics\n"
        "  - Auto-fit with _fit_text() to prevent text overflow\n"
        "  - Sequential Y positioning (each element placed after the measured height of the previous)\n"
        "  - SNS logo rendered from PNG at multiple sizes per slide type\n"
        "  - Footer bars with green/orange accent colors"
    )

    pdf.sub_section("Script Parser")
    pdf.body_text(
        "Function: parse_lecture_script()\n\n"
        "Parses the structured lecture text using regex to extract:\n"
        "  - Topic (from 'Topic: ...' line)\n"
        "  - Keywords (from 'Key Concepts: ...' line)\n"
        "  - Introduction (text between INTRODUCTION and KEY POINTS headers)\n"
        "  - Key Points (bullet items between KEY POINTS and CONCLUSION)\n"
        "  - Conclusion (text after CONCLUSION header)\n\n"
        "Caps at MAX_KEY_POINTS = 4 to keep total slides <= 10."
    )

    # --- 4.7 Video Generation ---
    pdf.add_page()
    pdf.section_title("4.7  Stage 7: Video Generation")
    pdf.body_text(
        "Module: mini_rag.py -> create_classroom_video()\n"
        "Libraries: MoviePy, Pillow, NumPy\n\n"
        "The video generation uses a FAST slide-clip approach:"
    )

    pdf.sub_section("Fast Slide-Clip Method (Current)")
    pdf.body_text(
        "Instead of rendering thousands of individual frames, the system:\n"
        "  1. Pre-renders each slide as a numpy array (one-time resize to 1280x720)\n"
        "  2. Computes timing per slide using compute_slide_timings()\n"
        "     - Word-count proportional: slides with more text get more screen time\n"
        "     - Structural slides (title, overview, thank-you) get fixed brief weights\n"
        "  3. Creates one ImageClip per slide with the calculated duration\n"
        "  4. Concatenates all clips with concatenate_videoclips()\n"
        "  5. Muxes with audio and encodes to H.264 MP4\n\n"
        "Performance: ~30-60 seconds (vs 15+ minutes for frame-by-frame rendering).\n"
        "Output: 1280x720, 24 FPS, H.264 video codec, AAC audio codec."
    )

    pdf.sub_section("Slide Timing Algorithm")
    pdf.body_text(
        "Function: compute_slide_timings()\n\n"
        "Distributes total audio duration across slides proportionally:\n"
        "  - Title slide: weight = 8 (brief)\n"
        "  - Overview slide: weight = 10 (brief)\n"
        "  - Introduction: weight = max(word_count, 15)\n"
        "  - Each key point: weight = max(word_count, 15)\n"
        "  - Conclusion: weight = max(word_count, 15)\n"
        "  - Thank You: weight = 6 (brief)\n\n"
        "  duration_i = (weight_i / total_weight) x total_audio_duration"
    )

    # ================================================================
    # 5. MODULE REFERENCE
    # ================================================================
    pdf.add_page()
    pdf.chapter_title("5", "Module Reference")

    modules = [
        ("app.py", "~447 lines", "Gradio Web Interface",
         "Entry point. Builds the web UI with Generator and History tabs. "
         "Handles file uploads, option toggles, pipeline execution, and history management. "
         "History is stored in output/history.json with file copies in output/history/<timestamp>/."),

        ("mini_rag.py", "~508 lines", "Pipeline Orchestrator",
         "Central pipeline engine. Coordinates all 7 stages in sequence. "
         "Contains configuration constants (TARGET_WORDS=900, VIDEO_WIDTH=1280, VIDEO_FPS=24). "
         "Implements PDF extraction, chunking, TTS, and video creation. "
         "Delegates to local_llm.py, vector_db.py, and ppt_generator.py for specialized tasks."),

        ("local_llm.py", "~361 lines", "LLM Text Generation",
         "Two-mode lecture generation. Phi-3 mode uses llama-cpp-python with a singleton model "
         "instance. Template mode uses TF-IDF keyword extraction, sentence scoring (keyword density "
         "60%, length 30%, position 10%), and transition phrase templates. "
         "Both modes output the same structured format."),

        ("vector_db.py", "~290 lines", "Vector Database",
         "Pure-Python implementation of TF-IDF vectorization, cosine similarity, and an in-memory "
         "vector store. No numpy/sklearn dependencies. Supports save/load to JSON. "
         "The build_and_search() convenience function handles the full embed-and-retrieve workflow."),

        ("ppt_generator.py", "~830 lines", "PowerPoint + Slide Images",
         "Dual-output module: generates .pptx files via python-pptx AND Pillow slide images "
         "for video rendering. Implements SNS branding (white theme, green/orange accents, logo). "
         "Includes script parser, heading extractor, and slide timing calculator. "
         "Dynamic text positioning prevents font overlap in video slides."),

        ("talking_head.py", "~514 lines", "Avatar Animation (Legacy)",
         "Cartoon avatar renderer with mouth sync, eye blinking, and body drawing. "
         "Originally used for frame-by-frame video generation. Now serves as the chalkboard "
         "fallback mode when no PPT slides are available. The avatar has been removed from "
         "the PPT slide rendering path for cleaner video output."),
    ]

    for name, lines, role, desc in modules:
        pdf.sub_section(f"{name}  ({lines})  -  {role}")
        pdf.body_text(desc)

    # ================================================================
    # 6. WEB INTERFACE
    # ================================================================
    pdf.add_page()
    pdf.chapter_title("6", "Web Interface (Gradio UI)")

    pdf.body_text(
        "The web interface is built with Gradio 6.x and runs on http://127.0.0.1:7860.\n"
        "Theme: gr.themes.Soft(primary_hue='blue')"
    )

    pdf.section_title("Generator Tab")
    pdf.body_text(
        "Left Column (Inputs):\n"
        "  - PDF file upload (accepts .pdf files)\n"
        "  - Search query text box\n"
        "  - Checkboxes: Phi-3 LLM, Vector RAG, Talking-Head, PPT Generation\n"
        "  - Generate button with progress tracking\n\n"
        "Right Column (Outputs):\n"
        "  - Lecture Script tab (read-only text)\n"
        "  - Audio tab (playable WAV)\n"
        "  - Video tab (playable MP4)\n"
        "  - PowerPoint tab (downloadable .pptx)"
    )

    pdf.section_title("History Tab")
    pdf.body_text(
        "  - Scrollable data table showing all past generations\n"
        "  - Columns: Time, PDF name, Query, Script Preview, Output types\n"
        "  - Click any row to reload its outputs in preview panes below\n"
        "  - Refresh button to update the table\n"
        "  - Auto-saves on every generation\n"
        "  - Keeps last 50 entries (old entries auto-cleaned)\n"
        "  - Persists across app restarts via output/history.json"
    )

    # ================================================================
    # 7. DATA FLOW DIAGRAM
    # ================================================================
    pdf.add_page()
    pdf.chapter_title("7", "Data Flow Diagram")

    pdf.code_block(
        "  USER uploads PDF + enters query via Gradio UI\n"
        "                    |\n"
        "                    v\n"
        "  +------------------------------------------+\n"
        "  | Stage 1: PDF Extraction (PyMuPDF/fitz)   |\n"
        "  | Input:  PDF file                         |\n"
        "  | Output: Raw text string                  |\n"
        "  +------------------------------------------+\n"
        "                    |\n"
        "                    v\n"
        "  +------------------------------------------+\n"
        "  | Stage 2: Sentence Chunking (regex)       |\n"
        "  | Input:  Raw text                         |\n"
        "  | Output: List of sentence chunks          |\n"
        "  +------------------------------------------+\n"
        "                    |\n"
        "                    v\n"
        "  +------------------------------------------+\n"
        "  | Stage 3: Vector RAG (TF-IDF + cosine)    |\n"
        "  | Input:  Chunks + query                   |\n"
        "  | Output: Top 25 relevant chunks           |\n"
        "  +------------------------------------------+\n"
        "                    |\n"
        "                    v\n"
        "  +------------------------------------------+\n"
        "  | Stage 4: LLM Generation (Phi-3 / tmpl)   |\n"
        "  | Input:  Relevant chunks + query          |\n"
        "  | Output: Structured script (~900 words)   |\n"
        "  +------------------------------------------+\n"
        "                    |\n"
        "          +---------+---------+\n"
        "          |         |         |\n"
        "          v         v         v\n"
        "  +----------+ +----------+ +-----------+\n"
        "  | Stage 5  | | Stage 6  | | Stage 6b  |\n"
        "  | TTS      | | PPT Gen  | | Slide Img |\n"
        "  | pyttsx3  | | pptx     | | Pillow    |\n"
        "  |          | |          | |           |\n"
        "  | Output:  | | Output:  | | Output:   |\n"
        "  | WAV file | | .pptx    | | PIL imgs  |\n"
        "  +----+-----+ +----------+ +-----+-----+\n"
        "       |                           |\n"
        "       +-------------+-------------+\n"
        "                     |\n"
        "                     v\n"
        "  +------------------------------------------+\n"
        "  | Stage 7: Video Generation (MoviePy)      |\n"
        "  | Input:  WAV audio + slide images         |\n"
        "  | Output: MP4 video (1280x720, 24fps)      |\n"
        "  +------------------------------------------+\n"
        "                     |\n"
        "                     v\n"
        "  +------------------------------------------+\n"
        "  | History: Save all outputs to disk         |\n"
        "  | output/history/<timestamp>/               |\n"
        "  +------------------------------------------+\n"
        "                     |\n"
        "                     v\n"
        "         USER sees results in Gradio UI\n"
    )

    # ================================================================
    # 8. FILE STRUCTURE
    # ================================================================
    pdf.add_page()
    pdf.chapter_title("8", "File & Directory Structure")

    pdf.code_block(
        "mini_rag/\n"
        "|-- app.py                        # Gradio web interface (entry point)\n"
        "|-- mini_rag.py                   # Pipeline orchestrator (7 stages)\n"
        "|-- local_llm.py                  # LLM generation (Phi-3 + template)\n"
        "|-- vector_db.py                  # TF-IDF vectorizer + vector store\n"
        "|-- ppt_generator.py              # PPT + Pillow slide rendering\n"
        "|-- talking_head.py               # Avatar animation (legacy fallback)\n"
        "|-- requirements.txt              # Python dependencies\n"
        "|-- SNS Institutions Logo.png     # Brand logo for slides\n"
        "|-- generate_project_doc.py       # This documentation generator\n"
        "|\n"
        "|-- output/\n"
        "|   |-- lecture_script.txt         # Generated lecture text\n"
        "|   |-- lecture.wav                # TTS audio output\n"
        "|   |-- demo.mp4                   # Final video output\n"
        "|   |-- lecture.pptx               # PowerPoint presentation\n"
        "|   |-- vector_store.json          # Saved vector database\n"
        "|   |-- history.json               # Generation history index\n"
        "|   |-- history/\n"
        "|       |-- 20260302_143022/       # Timestamped history entry\n"
        "|       |   |-- script.txt\n"
        "|       |   |-- lecture.wav\n"
        "|       |   |-- demo.mp4\n"
        "|       |   |-- lecture.pptx\n"
        "|       |-- 20260302_150510/\n"
        "|           |-- ...\n"
    )

    # ================================================================
    # 9. CONFIGURATION
    # ================================================================
    pdf.chapter_title("9", "Configuration & Parameters")

    widths2 = [55, 25, 110]
    pdf.table_row(["Parameter", "Value", "Description"], widths2, bold=True, fill=True)
    configs = [
        ["TARGET_WORDS", "900", "Target word count for lecture scripts (~5 min at 135 WPM)"],
        ["VIDEO_WIDTH", "1280", "Video frame width in pixels (720p HD)"],
        ["VIDEO_HEIGHT", "720", "Video frame height in pixels"],
        ["VIDEO_FPS", "24", "Video frames per second"],
        ["top_k", "25", "Number of chunks retrieved by vector search"],
        ["n_ctx", "4096", "Phi-3 context window size (tokens)"],
        ["n_threads", "4", "CPU threads for LLM inference"],
        ["max_tokens", "2200", "Maximum tokens Phi-3 can generate per request"],
        ["temperature", "0.7", "LLM sampling temperature (creativity)"],
        ["top_p", "0.9", "LLM nucleus sampling threshold"],
        ["TTS rate", "~135 WPM", "Speech rate (original rate - 65, min 110)"],
        ["MAX_KEY_POINTS", "4", "Max key point slides (keeps total <= 10 slides)"],
        ["History limit", "50", "Max history entries before auto-cleanup"],
    ]
    for c in configs:
        pdf.table_row(c, widths2)

    # ================================================================
    # 10. DEPENDENCIES
    # ================================================================
    pdf.add_page()
    pdf.chapter_title("10", "Dependencies & Requirements")

    pdf.section_title("requirements.txt")
    pdf.code_block(
        "PyMuPDF>=1.23.0\n"
        "pyttsx3>=2.90\n"
        "moviepy>=1.0.3\n"
        "Pillow>=10.0.0\n"
        "python-pptx>=0.6.21\n"
        "gradio>=4.0.0\n"
        "llama-cpp-python>=0.3.0"
    )

    pdf.section_title("System Requirements")
    pdf.body_text(
        "  - Python 3.10 or later (tested on 3.12)\n"
        "  - Windows 10/11 (for SAPI5 TTS engine)\n"
        "  - ~4GB RAM minimum (2.3GB for Phi-3 model + working memory)\n"
        "  - ~3GB disk space (model + dependencies + outputs)\n"
        "  - FFmpeg (bundled with MoviePy or installed separately)\n"
        "  - No internet connection required after initial setup"
    )

    pdf.section_title("External Model File")
    pdf.body_text(
        "The Phi-3 GGUF model must be downloaded separately and placed at:\n"
        "  E:\\llama_cpp\\Phi-3-mini-4k-instruct-q4.gguf\n\n"
        "Download from HuggingFace:\n"
        "  https://huggingface.co/microsoft/Phi-3-mini-4k-instruct-gguf\n\n"
        "The model path is configured in local_llm.py -> PHI3_MODEL_PATH"
    )

    # ================================================================
    # 11. HOW TO RUN
    # ================================================================
    pdf.chapter_title("11", "How to Run")

    pdf.section_title("Setup")
    pdf.code_block(
        "# 1. Create virtual environment\n"
        "python -m venv .venv\n"
        ".venv\\Scripts\\activate\n\n"
        "# 2. Install dependencies\n"
        "pip install -r requirements.txt\n\n"
        "# 3. Place Phi-3 model at E:\\llama_cpp\\\n"
        "#    (or update PHI3_MODEL_PATH in local_llm.py)\n\n"
        "# 4. Launch the web app\n"
        "python app.py\n\n"
        "# 5. Open browser at http://127.0.0.1:7860"
    )

    pdf.section_title("Usage")
    pdf.body_text(
        "  1. Upload a PDF file in the left panel\n"
        "  2. Enter a search query (e.g., 'machine learning basics')\n"
        "  3. Toggle options (Phi-3 LLM, Vector RAG, PPT generation)\n"
        "  4. Click 'Generate Lecture'\n"
        "  5. Wait for progress bar to complete (~1-2 min with Phi-3)\n"
        "  6. View results in the right panel tabs\n"
        "  7. Download video/PPT/audio as needed\n"
        "  8. Check History tab for past generations"
    )

    # ================================================================
    # 12. KEY ALGORITHMS
    # ================================================================
    pdf.add_page()
    pdf.chapter_title("12", "Key Algorithms Explained")

    pdf.section_title("TF-IDF Vectorization")
    pdf.body_text(
        "Purpose: Convert text into numerical vectors that capture semantic meaning.\n\n"
        "1. Tokenization: Split text into lowercase words >= 3 chars, remove stop words\n"
        "2. Document Frequency (DF): Count how many chunks contain each word\n"
        "3. Inverse Document Frequency: IDF(w) = log((N+1)/(DF(w)+1)) + 1\n"
        "   This gives HIGH weight to rare/specific words, LOW weight to common words\n"
        "4. Term Frequency: TF(w) = count(w) / total_words (normalized per document)\n"
        "5. Final vector: Each dimension = TF(w) x IDF(w)\n"
        "6. Sparse storage: Only non-zero dimensions stored (dict[int, float])"
    )

    pdf.section_title("Cosine Similarity Search")
    pdf.body_text(
        "Purpose: Find the most similar chunks to a user query.\n\n"
        "1. Embed the query using the same TF-IDF vectorizer\n"
        "2. For each stored chunk, compute:\n"
        "   cos(query, chunk) = sum(q[i]*c[i]) / (||q|| * ||c||)\n"
        "3. Sort by similarity score (descending)\n"
        "4. Return top-K chunks (default K=25)\n\n"
        "Optimization: Only iterate over shared dimensions (sparse dot product)."
    )

    pdf.section_title("Sentence Scoring (Template Mode)")
    pdf.body_text(
        "Purpose: Select the most informative sentences when LLM is unavailable.\n\n"
        "Score = keyword_density * 0.6 + length_score * 0.3 + position_score * 0.1\n\n"
        "  keyword_density = count(keywords in sentence) / total_words\n"
        "  length_score    = 1.0 for 15-40 words, 0.7 for 41-60, 0.4 for 60+, 0.2 for <8\n"
        "  position_score  = max(0.5, 1.0 - position * 0.05)  (earlier = better)"
    )

    pdf.section_title("Slide Timing Synchronization")
    pdf.body_text(
        "Purpose: Sync PPT slides with audio narration.\n\n"
        "Each slide gets screen time proportional to its content word count:\n"
        "  weight_i = word_count(slide_i_content)  [min 15 for content slides]\n"
        "  weight_title = 8, weight_overview = 10, weight_thankyou = 6  [fixed]\n"
        "  duration_i = (weight_i / sum(all_weights)) x total_audio_duration\n\n"
        "This ensures the introduction slide stays visible during the spoken intro, "
        "key point slides during their respective explanations, etc."
    )

    # ================================================================
    # 13. FUTURE ENHANCEMENTS
    # ================================================================
    pdf.add_page()
    pdf.chapter_title("13", "Future Enhancements")

    enhancements = [
        "GPU Acceleration: Set n_gpu_layers > 0 for CUDA-enabled GPUs to speed up Phi-3 inference",
        "Multiple Voices: Add voice selection (male/female/accent) in the TTS stage",
        "Slide Transitions: Add fade/wipe transitions between slides in the video",
        "Background Music: Add soft background music track under the narration",
        "Multi-language: Support non-English PDFs and lecture generation",
        "Larger Models: Support Phi-3-medium or Llama-3 for higher quality generation",
        "Image Extraction: Extract and include diagrams/figures from the PDF in slides",
        "Quiz Generation: Auto-generate quiz questions from the lecture content",
        "Export Formats: Support SCORM, HTML5, or LMS-compatible output formats",
        "Batch Processing: Process multiple PDFs in a queue with progress tracking",
    ]
    for e in enhancements:
        pdf.bullet(e)

    pdf.ln(10)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(0, 130, 60)
    pdf.cell(0, 10, "End of Documentation", align="C")

    # ── Save PDF ──
    os.makedirs("output", exist_ok=True)
    pdf.output(OUTPUT_PATH)
    print(f"\nPDF saved to: {os.path.abspath(OUTPUT_PATH)}")
    return OUTPUT_PATH


if __name__ == "__main__":
    build_pdf()
