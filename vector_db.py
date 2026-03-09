"""
vector_db.py
============
A pure-Python vector database for embedding-based RAG retrieval.

No external libraries — no numpy, no scikit-learn, no downloads.

Components
----------
1. TFIDFVectorizer  – converts text into TF-IDF sparse vectors
2. cosine_similarity – measures how similar two vectors are (0.0 to 1.0)
3. VectorStore      – in-memory vector DB with add, search, save, load

How TF-IDF works:
  TF  (Term Frequency)  = how often word appears in THIS chunk
  IDF (Inverse Doc Freq) = log(total docs / docs containing word)
  TF-IDF = TF * IDF  → common-everywhere words get LOW score,
                        rare-but-present words get HIGH score

How cosine similarity works:
  cos(A, B) = dot(A, B) / (||A|| * ||B||)
  = 1.0 when vectors point same direction (identical meaning)
  = 0.0 when completely unrelated
"""

import re
import math
import json
from collections import Counter


# ---------------------------------------------------------------------------
#  Stop words (same list as local_llm.py for consistency)
# ---------------------------------------------------------------------------
STOP_WORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
    "have", "has", "had", "do", "does", "did", "will", "would", "could",
    "should", "may", "might", "shall", "can", "this", "that", "these",
    "those", "it", "its", "we", "they", "he", "she", "i", "you", "our",
    "their", "his", "her", "as", "if", "so", "also", "which", "who",
    "what", "when", "where", "how", "not", "no", "than", "then", "such",
    "each", "all", "any", "both", "more", "most", "other", "some",
    "into", "about", "after", "before", "between", "through", "during",
    "while", "among", "over", "under", "up", "out", "off", "down",
    "very", "just", "only", "here", "there", "now", "still", "well",
}


def tokenize(text: str) -> list[str]:
    """Lowercase and split text into word tokens, removing stop words."""
    tokens = re.findall(r"\b[a-z]{3,}\b", text.lower())
    return [t for t in tokens if t not in STOP_WORDS]


# =========================================================================
#  1. TF-IDF VECTORIZER
# =========================================================================
class TFIDFVectorizer:
    """
    Builds a vocabulary from documents and converts text to TF-IDF vectors.

    Usage:
        vec = TFIDFVectorizer()
        vec.fit(["doc one text", "doc two text", ...])
        embedding = vec.transform("some query text")
    """

    def __init__(self):
        self.vocabulary: dict[str, int] = {}   # word -> index
        self.idf: dict[str, float] = {}        # word -> IDF weight
        self.num_docs: int = 0

    def fit(self, documents: list[str]) -> "TFIDFVectorizer":
        """Learn vocabulary and IDF weights from a list of documents."""
        self.num_docs = len(documents)
        if self.num_docs == 0:
            return self

        # Count document frequency (how many docs contain each word)
        df: Counter = Counter()
        all_words: set[str] = set()

        for doc in documents:
            tokens = set(tokenize(doc))  # unique tokens per doc
            for tok in tokens:
                df[tok] += 1
            all_words.update(tokens)

        # Build vocabulary (sorted for determinism)
        self.vocabulary = {word: idx for idx, word in enumerate(sorted(all_words))}

        # Compute IDF: log( (N + 1) / (df + 1) ) + 1  (smoothed)
        self.idf = {}
        for word in self.vocabulary:
            self.idf[word] = math.log((self.num_docs + 1) / (df[word] + 1)) + 1.0

        return self

    def transform(self, text: str) -> dict[int, float]:
        """
        Convert a text string into a sparse TF-IDF vector.

        Returns a dict of {dimension_index: tfidf_value}.
        Sparse format = only stores non-zero entries (memory efficient).
        """
        tokens = tokenize(text)
        if not tokens:
            return {}

        # Compute TF (term frequency) for this text
        tf_counts = Counter(tokens)
        total = len(tokens)

        vector: dict[int, float] = {}
        for word, count in tf_counts.items():
            if word in self.vocabulary:
                idx = self.vocabulary[word]
                tf = count / total                  # normalized TF
                tfidf = tf * self.idf.get(word, 1.0)
                vector[idx] = tfidf

        return vector

    def get_vocab_size(self) -> int:
        """Return the size of the vocabulary."""
        return len(self.vocabulary)

    def get_top_terms(self, vector: dict[int, float], top_n: int = 5) -> list[str]:
        """Get the top_n highest-scoring terms from a vector (for debugging)."""
        idx_to_word = {idx: word for word, idx in self.vocabulary.items()}
        sorted_dims = sorted(vector.items(), key=lambda x: -x[1])
        return [idx_to_word[idx] for idx, _ in sorted_dims[:top_n] if idx in idx_to_word]


# =========================================================================
#  2. COSINE SIMILARITY
# =========================================================================
def cosine_similarity(vec_a: dict[int, float], vec_b: dict[int, float]) -> float:
    """
    Compute cosine similarity between two sparse vectors.

    cos(A, B) = sum(A[i]*B[i]) / (||A|| * ||B||)

    Returns: float between 0.0 (completely different) and 1.0 (identical).
    """
    if not vec_a or not vec_b:
        return 0.0

    # Dot product (only over shared dimensions)
    shared_keys = set(vec_a.keys()) & set(vec_b.keys())
    dot_product = sum(vec_a[k] * vec_b[k] for k in shared_keys)

    # Magnitudes
    mag_a = math.sqrt(sum(v * v for v in vec_a.values()))
    mag_b = math.sqrt(sum(v * v for v in vec_b.values()))

    if mag_a == 0 or mag_b == 0:
        return 0.0

    return dot_product / (mag_a * mag_b)


# =========================================================================
#  3. VECTOR STORE (in-memory vector database)
# =========================================================================
class VectorStore:
    """
    A simple in-memory vector database.

    Stores text chunks alongside their embedding vectors.
    Supports similarity search, save to JSON, and load from JSON.

    Usage:
        store = VectorStore()
        store.add("chunk_0", "some text...", {0: 0.5, 3: 0.8, ...})
        results = store.search(query_vector, top_k=5)
        store.save("output/vector_store.json")
    """

    def __init__(self):
        self.entries: list[dict] = []
        # Each entry: {"id": str, "text": str, "vector": dict[int, float]}

    def add(self, chunk_id: str, text: str, vector: dict[int, float]) -> None:
        """Add a chunk with its text and embedding vector to the store."""
        self.entries.append({
            "id": chunk_id,
            "text": text,
            "vector": vector,
        })

    def search(
        self, query_vector: dict[int, float], top_k: int = 5
    ) -> list[tuple[float, str, str]]:
        """
        Find the top_k most similar chunks to the query vector.

        Returns: list of (similarity_score, chunk_id, chunk_text)
                 sorted by score descending.
        """
        scored: list[tuple[float, str, str]] = []
        for entry in self.entries:
            score = cosine_similarity(query_vector, entry["vector"])
            scored.append((score, entry["id"], entry["text"]))

        scored.sort(key=lambda x: -x[0])
        return scored[:top_k]

    def count(self) -> int:
        """Return number of stored chunks."""
        return len(self.entries)

    def stats(self) -> dict:
        """Return basic statistics about the vector store."""
        if not self.entries:
            return {"count": 0, "avg_vector_dims": 0}
        avg_dims = sum(len(e["vector"]) for e in self.entries) / len(self.entries)
        return {
            "count": len(self.entries),
            "avg_vector_dims": round(avg_dims, 1),
        }

    def save(self, filepath: str) -> None:
        """Save the vector store to a JSON file."""
        # Convert dict keys from int to str for JSON serialization
        serializable = []
        for entry in self.entries:
            serializable.append({
                "id": entry["id"],
                "text": entry["text"],
                "vector": {str(k): v for k, v in entry["vector"].items()},
            })

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump({
                "version": "1.0",
                "count": len(self.entries),
                "entries": serializable,
            }, f, indent=2, ensure_ascii=False)

    def load(self, filepath: str) -> "VectorStore":
        """Load the vector store from a JSON file."""
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.entries = []
        for entry in data.get("entries", []):
            self.entries.append({
                "id": entry["id"],
                "text": entry["text"],
                "vector": {int(k): v for k, v in entry["vector"].items()},
            })
        return self


# =========================================================================
#  CONVENIENCE: one-shot embed & retrieve
# =========================================================================
def build_and_search(
    chunks: list[str], query: str, top_k: int = 10
) -> tuple[list[str], VectorStore, TFIDFVectorizer]:
    """
    Convenience function: given raw chunks and a query, returns:
      - top_k most relevant chunk texts
      - the VectorStore (for inspection / saving)
      - the fitted TFIDFVectorizer

    This is what mini_rag.py calls in Step 3.
    """
    # 1. Build vectorizer from all chunks
    vectorizer = TFIDFVectorizer()
    vectorizer.fit(chunks)

    # 2. Embed all chunks and add to vector store
    store = VectorStore()
    for i, chunk in enumerate(chunks):
        vector = vectorizer.transform(chunk)
        store.add(f"chunk_{i}", chunk, vector)

    # 3. Embed the query
    query_vector = vectorizer.transform(query)

    # 4. Search
    results = store.search(query_vector, top_k=top_k)

    # 5. Return just the texts (and store/vectorizer for caller to inspect)
    relevant_texts = [text for score, cid, text in results if score > 0.0]
    return relevant_texts, store, vectorizer
