# Mini RAG Prototype

A lightweight **Retrieval-Augmented Generation** pipeline demo in Python.  
Now upgraded with a **Local LLM Prototype** for structured lecture generation —  
no downloads, no external APIs, no internet required.

## Pipeline Overview

```
PDF ──► Text Extraction ──► Sentence Chunking ──► Keyword Retrieval (RAG)
                                                         │
                                                         ▼
                              demo.mp4 ◄── MoviePy ◄── TTS ◄── Lecture Script
```

| Step | What happens | Library |
|------|-------------|---------|
| 1 | Extract text from PDF | PyMuPDF (`fitz`) |
| 2 | Split text into sentence chunks | regex |
| 3 | Retrieve relevant chunks (keyword matching) | built-in |
| 4 | Generate a ~1-minute lecture script | built-in |
| 5 | Convert script to speech (offline) | pyttsx3 |
| 6 | Create classroom video | MoviePy + Pillow |

## Setup

```bash
# Create a virtual environment (recommended)
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux

# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
# Basic – uses a default query
python mini_rag.py sample.pdf

# With a custom search query
python mini_rag.py sample.pdf "machine learning neural networks"
```

## Generate a Sample PDF (for testing)

A helper script is included:

```bash
python create_sample_pdf.py
```

This creates `sample.pdf` with demo content about AI and machine learning.

## Outputs

All outputs are written to the `output/` folder:

| File | Description |
|------|-------------|
| `output/lecture_script.txt` | The generated lecture text |
| `output/lecture.wav` | Synthesised speech audio |
| `output/demo.mp4` | Final classroom-style video |

## Requirements

- Python 3.9+
- FFmpeg (required by MoviePy for video encoding)
  - Windows: `pip install imageio-ffmpeg` (bundled) or install via chocolatey
  - macOS: `brew install ffmpeg`
  - Linux: `sudo apt install ffmpeg`

## Project Structure

```
mini_rag/
├── mini_rag.py            # Main pipeline script
├── create_sample_pdf.py   # Helper to generate a test PDF
├── requirements.txt       # Python dependencies
├── README.md              # This file
└── output/                # Generated outputs (created at runtime)
    ├── lecture_script.txt
    ├── lecture.wav
    └── demo.mp4
```
