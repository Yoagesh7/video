"""
test_llm.py
===========
Quick self-test for the local_llm prototype.
No external libraries needed -- runs with built-in Python only.

Usage:
    python test_llm.py
"""

import sys
import os

# Force UTF-8 output on Windows
sys.stdout.reconfigure(encoding="utf-8")

# Make sure we import from the same folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from local_llm import (
    extract_keywords,
    select_best_sentences,
    generate_structured_lecture,
)

# ---------------------------------------------------------------------------
#  Sample test data
# ---------------------------------------------------------------------------
SAMPLE_CHUNKS = [
    "Machine learning is a subset of artificial intelligence that enables systems "
    "to learn and improve from experience without being explicitly programmed.",
    "Neural networks are computing systems inspired by biological neural networks "
    "that form the basis of deep learning algorithms.",
    "Supervised learning involves training a model on labelled data so that it can "
    "classify new examples or predict numerical values.",
    "Unsupervised learning algorithms discover hidden patterns or data groupings "
    "without the need for labelled responses.",
    "Reinforcement learning trains an agent to make sequences of decisions by "
    "rewarding correct actions and penalising incorrect ones.",
    "Natural language processing allows computers to understand, interpret, and "
    "generate human language in a useful way.",
    "Data preprocessing is a crucial first step that involves cleaning, transforming, "
    "and organising raw data before feeding it to a model.",
]

QUERY = "machine learning neural networks"

PASS_MSG = "  [PASS]"
FAIL_MSG = "  [FAIL]"


# ---------------------------------------------------------------------------
#  Test 1 - Keyword extraction
# ---------------------------------------------------------------------------
def test_keyword_extraction():
    print("\n[TEST 1] Keyword Extraction")
    keywords = extract_keywords(SAMPLE_CHUNKS, top_n=8)
    print(f"  Keywords: {keywords}")
    assert isinstance(keywords, list), "Should return a list"
    assert len(keywords) > 0, "Should extract at least one keyword"
    joined = " ".join(keywords)
    assert "learning" in joined or "neural" in joined, \
        f"Expected 'learning' or 'neural' in keywords, got: {keywords}"
    print(PASS_MSG)


# ---------------------------------------------------------------------------
#  Test 2 - Sentence selection
# ---------------------------------------------------------------------------
def test_sentence_selection():
    print("\n[TEST 2] Sentence Selection")
    kw = extract_keywords(SAMPLE_CHUNKS)
    sentences = select_best_sentences(SAMPLE_CHUNKS, kw, max_count=4)
    print(f"  Selected {len(sentences)} sentences")
    for s in sentences:
        print(f"    - {s[:80]}...")
    assert len(sentences) > 0, "Should select at least one sentence"
    assert all(isinstance(s, str) for s in sentences), "All entries should be strings"
    print(PASS_MSG)


# ---------------------------------------------------------------------------
#  Test 3 - Full lecture generation
# ---------------------------------------------------------------------------
def test_full_lecture():
    print("\n[TEST 3] Full Structured Lecture Generation")
    lecture = generate_structured_lecture(SAMPLE_CHUNKS, QUERY)
    print("\n" + "-" * 60)
    print(lecture)
    print("-" * 60)

    assert "INTRODUCTION" in lecture, "Lecture must contain INTRODUCTION section"
    assert "KEY POINTS" in lecture, "Lecture must contain KEY POINTS section"
    assert "CONCLUSION" in lecture, "Lecture must contain CONCLUSION section"
    assert len(lecture.split()) >= 50, "Lecture should have at least 50 words"
    print(PASS_MSG)


# ---------------------------------------------------------------------------
#  Test 4 - Empty input graceful handling
# ---------------------------------------------------------------------------
def test_empty_input():
    print("\n[TEST 4] Graceful Handling of Empty/Minimal Input")
    lecture = generate_structured_lecture([], "empty topic")
    assert isinstance(lecture, str), "Should return a string even with no chunks"
    lecture_single = generate_structured_lecture(["Short."], "minimal")
    assert isinstance(lecture_single, str)
    print(PASS_MSG)


# ---------------------------------------------------------------------------
#  Run all tests
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("  Local LLM Prototype -- Self-Test Suite")
    print("=" * 60)

    results = []
    for test_fn in [test_keyword_extraction, test_sentence_selection,
                    test_full_lecture, test_empty_input]:
        try:
            test_fn()
            results.append(("PASS", test_fn.__name__))
        except Exception as exc:
            print(f"  [FAIL] -- {exc}")
            results.append(("FAIL", test_fn.__name__))

    print("\n" + "=" * 60)
    print("  Results Summary")
    print("=" * 60)
    for status, name in results:
        icon = "[OK] " if status == "PASS" else "[!!] "
        print(f"  {icon} {name}")

    failed = sum(1 for s, _ in results if s == "FAIL")
    print(f"\n  {len(results) - failed}/{len(results)} tests passed.")
    print("=" * 60)
    sys.exit(0 if failed == 0 else 1)
