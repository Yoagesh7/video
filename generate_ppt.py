"""
generate_ppt.py
===============
Standalone script: give it a PDF, get a PowerPoint presentation.

Takes a PDF file, runs it through the mini RAG pipeline
(extract text -> chunk -> retrieve -> generate lecture -> build PPT),
and outputs a .pptx file.

Usage:
    python generate_ppt.py sample.pdf "machine learning"
    python generate_ppt.py sample.pdf                      # default query
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mini_rag import extract_text_from_pdf, split_into_chunks, retrieve_relevant_chunks
from local_llm import generate_structured_lecture
from ppt_generator import generate_ppt

OUTPUT_DIR = "output"
PPT_FILE = os.path.join(OUTPUT_DIR, "lecture.pptx")


def main():
    if len(sys.argv) < 2:
        print("Usage:  python generate_ppt.py <pdf_file> [search_query]")
        print('Example: python generate_ppt.py sample.pdf "machine learning"')
        sys.exit(1)

    pdf_path = sys.argv[1]
    query = sys.argv[2] if len(sys.argv) > 2 else "summary overview introduction"

    if not os.path.isfile(pdf_path):
        print(f"Error: PDF file not found -- '{pdf_path}'")
        sys.exit(1)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("=" * 60)
    print("  PDF -> PowerPoint Generator")
    print("=" * 60 + "\n")

    # Step 1: Extract text
    text = extract_text_from_pdf(pdf_path)

    # Step 2: Chunk
    chunks = split_into_chunks(text)

    # Step 3: Retrieve relevant chunks (use all chunks for max content)
    relevant = retrieve_relevant_chunks(chunks, query)

    # Step 4: Generate structured lecture (pass ALL chunks for full content)
    print("[4] Generating structured lecture ...")
    # Combine retrieved + all chunks for maximum PDF content coverage
    all_content = list(relevant)
    for c in chunks:
        if c not in all_content:
            all_content.append(c)
    script = generate_structured_lecture(all_content, query)
    print(f"    Lecture generated ({len(script.split())} words)\n")

    # Save script for debugging
    script_file = os.path.join(OUTPUT_DIR, "lecture_script.txt")
    with open(script_file, "w", encoding="utf-8") as f:
        f.write(script)

    # Step 5: Generate PPT
    print("[5] Building PowerPoint presentation ...")
    ppt_path = generate_ppt(script, PPT_FILE)

    print("\n" + "=" * 60)
    print("  Done!")
    print("=" * 60)
    print(f"  PowerPoint : {ppt_path}")
    print("=" * 60)


if __name__ == "__main__":
    main()
