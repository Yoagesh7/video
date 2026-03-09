"""
test_vector_db.py
=================
Self-test for the vector database (TF-IDF + cosine similarity + VectorStore).
Pure Python -- no external libraries needed.

Usage:
    python test_vector_db.py
"""

import sys
import os
import json
import tempfile

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from vector_db import (
    TFIDFVectorizer,
    VectorStore,
    cosine_similarity,
    build_and_search,
    tokenize,
)

PASS_MSG = "  [PASS]"

# Sample data
CHUNKS = [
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
    "Computer vision enables machines to gain high-level understanding from digital "
    "images or videos, leading to applications like self-driving cars.",
    "Transfer learning allows a model trained on one task to be reused for a "
    "different but related task, saving significant training time.",
    "Gradient descent is an optimisation algorithm used to minimise the loss "
    "function and find the best parameters for a model.",
]


# ---------------------------------------------------------------------------
def test_tokenizer():
    print("\n[TEST 1] Tokenizer")
    tokens = tokenize("Machine learning is a great field of study!")
    print(f"  Tokens: {tokens}")
    assert "machine" in tokens, "Should lowercase"
    assert "is" not in tokens, "Should remove stop words"
    assert "a" not in tokens, "Should remove short stop words"
    assert len(tokens) > 0
    print(PASS_MSG)


# ---------------------------------------------------------------------------
def test_tfidf_vectorizer():
    print("\n[TEST 2] TF-IDF Vectorizer")
    vec = TFIDFVectorizer()
    vec.fit(CHUNKS)
    print(f"  Vocab size: {vec.get_vocab_size()} words")
    assert vec.get_vocab_size() > 20, "Should build non-trivial vocabulary"

    embedding = vec.transform("machine learning algorithms")
    print(f"  Embedding dimensions: {len(embedding)}")
    assert len(embedding) > 0, "Should produce non-empty vector"

    top = vec.get_top_terms(embedding, top_n=3)
    print(f"  Top terms: {top}")
    assert len(top) > 0
    print(PASS_MSG)


# ---------------------------------------------------------------------------
def test_cosine_similarity():
    print("\n[TEST 3] Cosine Similarity")
    vec = TFIDFVectorizer()
    vec.fit(CHUNKS)

    # Identical texts should be ~1.0
    v1 = vec.transform("neural networks deep learning")
    sim_same = cosine_similarity(v1, v1)
    print(f"  Same text similarity: {sim_same:.4f}")
    assert abs(sim_same - 1.0) < 0.001, f"Identical should be ~1.0, got {sim_same}"

    # Similar texts should be high
    v2 = vec.transform("neural network algorithms")
    sim_similar = cosine_similarity(v1, v2)
    print(f"  Similar texts: {sim_similar:.4f}")
    assert sim_similar > 0.3, f"Similar texts should score >0.3, got {sim_similar}"

    # Unrelated texts should be low
    v3 = vec.transform("cooking recipes breakfast eggs")
    sim_unrelated = cosine_similarity(v1, v3)
    print(f"  Unrelated texts: {sim_unrelated:.4f}")
    assert sim_unrelated < sim_similar, "Unrelated should score lower than similar"

    # Empty vectors
    sim_empty = cosine_similarity({}, v1)
    assert sim_empty == 0.0, "Empty vector should give 0.0"
    print(PASS_MSG)


# ---------------------------------------------------------------------------
def test_vector_store_search():
    print("\n[TEST 4] VectorStore Search")
    vec = TFIDFVectorizer()
    vec.fit(CHUNKS)

    store = VectorStore()
    for i, chunk in enumerate(CHUNKS):
        v = vec.transform(chunk)
        store.add(f"chunk_{i}", chunk, v)

    print(f"  Stored {store.count()} chunks")
    assert store.count() == len(CHUNKS)

    query_vec = vec.transform("neural networks deep learning")
    results = store.search(query_vec, top_k=3)
    print(f"  Top 3 results:")
    for score, cid, text in results:
        print(f"    [{score:.3f}] {cid}: {text[:60]}...")

    # The neural networks chunk should be #1
    assert "neural" in results[0][2].lower(), \
        f"Top result should mention neural, got: {results[0][2][:50]}"
    print(PASS_MSG)


# ---------------------------------------------------------------------------
def test_save_load():
    print("\n[TEST 5] Save / Load Roundtrip")
    vec = TFIDFVectorizer()
    vec.fit(CHUNKS[:3])

    store = VectorStore()
    for i, chunk in enumerate(CHUNKS[:3]):
        store.add(f"c_{i}", chunk, vec.transform(chunk))

    # Save to temp file
    tmp = os.path.join(tempfile.gettempdir(), "test_vdb.json")
    store.save(tmp)
    print(f"  Saved to: {tmp}")
    assert os.path.exists(tmp)

    # Load into new store
    store2 = VectorStore()
    store2.load(tmp)
    assert store2.count() == store.count(), \
        f"Loaded count {store2.count()} != original {store.count()}"

    # Search should work on loaded store
    qv = vec.transform("machine learning")
    r1 = store.search(qv, top_k=1)
    r2 = store2.search(qv, top_k=1)
    assert r1[0][1] == r2[0][1], "Same top result after load"

    os.remove(tmp)
    print(PASS_MSG)


# ---------------------------------------------------------------------------
def test_build_and_search():
    print("\n[TEST 6] End-to-End build_and_search()")
    results, store, vectorizer = build_and_search(
        CHUNKS, "neural networks deep learning", top_k=5
    )
    print(f"  Results: {len(results)} chunks")
    print(f"  Store: {store.count()} indexed, vocab: {vectorizer.get_vocab_size()}")

    assert len(results) > 0, "Should return at least one result"
    assert len(results) <= 5, "Should respect top_k"

    # First result should be about neural networks
    assert "neural" in results[0].lower(), \
        f"Top result should mention neural, got: {results[0][:50]}"
    print(PASS_MSG)


# ---------------------------------------------------------------------------
def test_empty_input():
    print("\n[TEST 7] Graceful Empty Input")
    results, store, vec = build_and_search([], "anything", top_k=3)
    assert results == [], "Empty chunks should give empty results"
    assert store.count() == 0

    vec2 = TFIDFVectorizer()
    vec2.fit([])
    assert vec2.get_vocab_size() == 0
    v = vec2.transform("hello world")
    assert v == {}
    print(PASS_MSG)


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("  Vector Database -- Self-Test Suite")
    print("=" * 60)

    tests = [
        test_tokenizer, test_tfidf_vectorizer, test_cosine_similarity,
        test_vector_store_search, test_save_load,
        test_build_and_search, test_empty_input,
    ]
    results = []
    for fn in tests:
        try:
            fn()
            results.append(("PASS", fn.__name__))
        except Exception as exc:
            print(f"  [FAIL] -- {exc}")
            results.append(("FAIL", fn.__name__))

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
