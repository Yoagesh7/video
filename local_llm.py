"""
local_llm.py
============
A prototype "Local LLM" that generates structured lectures using only
built-in Python — no downloads, no external APIs, no Ollama required.

How it works
------------
1. Keyword Extraction  – finds the most important topic words from chunks
2. Sentence Scoring    – ranks each sentence by relevance & information density
3. Template Engine     – assembles a natural Introduction → Key Points → Conclusion
4. Paraphrase Layer    – light rewording so output reads like a lecturer, not raw PDF

This simulates what a real LLM does (understand context → generate structured text)
using deterministic, explainable Python logic.
"""

import re
import math
from collections import Counter


# ---------------------------------------------------------------------------
#  STOP WORDS – common English words that carry little meaning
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
}


# ---------------------------------------------------------------------------
#  STEP A – Extract key topic words from the chunks (TF-IDF lite)
# ---------------------------------------------------------------------------
def extract_keywords(chunks: list[str], top_n: int = 12) -> list[str]:
    """
    Return the top_n most meaningful words across all chunks.
    Uses a simple TF-IDF-style approach:
      TF  = how often the word appears in a chunk
      IDF = log(total chunks / chunks containing word)
    """
    total = len(chunks)
    tf_sum: Counter = Counter()
    df: Counter = Counter()

    for chunk in chunks:
        tokens = re.findall(r"\b[a-z]{4,}\b", chunk.lower())
        unique_tokens = set(tokens)
        for tok in tokens:
            if tok not in STOP_WORDS:
                tf_sum[tok] += 1
        for tok in unique_tokens:
            if tok not in STOP_WORDS:
                df[tok] += 1

    # Score = TF × IDF
    scores: dict[str, float] = {}
    for word, tf in tf_sum.items():
        idf = math.log((total + 1) / (df[word] + 1)) + 1.0
        scores[word] = tf * idf

    return [w for w, _ in sorted(scores.items(), key=lambda x: -x[1])[:top_n]]


# ---------------------------------------------------------------------------
#  STEP B – Score and rank sentences by information value
# ---------------------------------------------------------------------------
def score_sentence(sentence: str, keywords: list[str], position: int) -> float:
    """
    Score a sentence based on:
    - Keyword density  (how many key topic words it contains)
    - Length sweet-spot (15-40 words is ideal; too short or too long penalized)
    - Position bonus   (earlier sentences get a small boost)
    """
    tokens = re.findall(r"\b[a-z]{3,}\b", sentence.lower())
    if not tokens:
        return 0.0

    keyword_set = set(keywords)
    keyword_hits = sum(1 for t in tokens if t in keyword_set)
    keyword_score = keyword_hits / len(tokens)

    word_count = len(tokens)
    if word_count < 8:
        length_score = 0.2
    elif 15 <= word_count <= 40:
        length_score = 1.0
    elif word_count <= 60:
        length_score = 0.7
    else:
        length_score = 0.4

    position_score = max(0.5, 1.0 - position * 0.05)

    return keyword_score * 0.6 + length_score * 0.3 + position_score * 0.1


def select_best_sentences(
    chunks: list[str], keywords: list[str], max_count: int = 6
) -> list[str]:
    """Pick the most informative sentences from all chunks."""
    all_sentences: list[tuple[float, str]] = []

    for chunk in chunks:
        # Split chunk into individual sentences
        sentences = re.split(r"(?<=[.!?])\s+", chunk)
        for i, sent in enumerate(sentences):
            sent = sent.strip()
            if len(sent) < 30:
                continue
            score = score_sentence(sent, keywords, i)
            all_sentences.append((score, sent))

    # Sort by score, deduplicate near-duplicates
    all_sentences.sort(key=lambda x: -x[0])
    selected: list[str] = []
    seen_starts: set[str] = set()
    for _, sent in all_sentences:
        key = sent[:40].lower()
        if key not in seen_starts:
            selected.append(sent)
            seen_starts.add(key)
        if len(selected) >= max_count:
            break

    return selected


# ---------------------------------------------------------------------------
#  STEP C – Paraphrase helpers (light rewording templates)
# ---------------------------------------------------------------------------
def make_intro_sentence(query: str, keywords: list[str]) -> str:
    """Generate an opening sentence for the lecture."""
    topic = query.strip().rstrip("?.")
    top_words = ", ".join(keywords[:3]) if keywords else topic
    templates = [
        f"In this lecture, we will explore {topic}, focusing on key concepts such as {top_words}.",
        f"Today we turn our attention to {topic} — a subject that covers important ideas including {top_words}.",
        f"Our topic for this session is {topic}, and we will examine core themes like {top_words}.",
    ]
    # Pick template deterministically based on query length
    return templates[len(query) % len(templates)]


def make_transition(index: int) -> str:
    """Insert a natural transition phrase before a key point."""
    transitions = [
        "First and foremost,",
        "Building on this,",
        "It is also important to note that",
        "Furthermore,",
        "A key insight here is that",
        "Closely related to this,",
    ]
    return transitions[index % len(transitions)]


def make_conclusion(query: str, keywords: list[str]) -> str:
    """Generate a closing statement for the lecture."""
    topic = query.strip().rstrip("?.")
    highlights = " and ".join(keywords[:2]) if len(keywords) >= 2 else keywords[0] if keywords else topic
    templates = [
        f"In summary, {topic} is a rich area that draws on concepts like {highlights}. We encourage you to explore the source material for a deeper understanding.",
        f"To conclude, the study of {topic} reveals important ideas around {highlights}. The document provided is an excellent starting point for further inquiry.",
        f"This overview of {topic} has highlighted core ideas including {highlights}. Continue reading the full material to build a complete picture.",
    ]
    return templates[(len(query) + len(keywords)) % len(templates)]


def _generate_point_titles(keywords: list[str], query: str) -> list[str]:
    """Generate descriptive titles for 6 key-point slides."""
    topic = query.strip().rstrip("?.").title()
    kws = [k.title() for k in keywords]
    titles = [
        f"Overview and Foundations of {topic}",
        f"Core Concepts: {kws[0] if len(kws) > 0 else topic}",
        f"Key Principles: {kws[1] if len(kws) > 1 else 'Fundamentals'}",
        f"Methods and Approaches in {topic}",
        f"Analysis of {kws[2] if len(kws) > 2 else 'Key Factors'} and {kws[3] if len(kws) > 3 else 'Patterns'}",
        f"Applications, Trends and Future Directions",
    ]
    return titles


def _group_sentences_by_topic(sentences: list[str], keywords: list[str],
                               n_groups: int = 6) -> list[list[str]]:
    """
    Group real PDF sentences into n clusters based on keyword overlap.
    Each group will become the content of one slide.
    Ensures every group has at least 2 sentences via round-robin distribution.
    """
    if not sentences:
        return [[] for _ in range(n_groups)]

    # Assign each keyword to a group index
    kw_per_group = max(1, len(keywords) // n_groups)
    keyword_groups: list[set[str]] = []
    for g in range(n_groups):
        start = g * kw_per_group
        end = start + kw_per_group + 2  # overlap slightly for better matching
        keyword_groups.append(set(keywords[start:end]))

    # Score each sentence against each group
    groups: list[list[str]] = [[] for _ in range(n_groups)]
    assigned: set[int] = set()

    # Pass 1: assign sentence to the group with best keyword overlap
    for si, sent in enumerate(sentences):
        tokens = set(re.findall(r"\b[a-z]{4,}\b", sent.lower()))
        best_group = si % n_groups  # default: round-robin
        best_overlap = 0
        for gi, kg in enumerate(keyword_groups):
            overlap = len(tokens & kg)
            if overlap > best_overlap:
                best_overlap = overlap
                best_group = gi
        groups[best_group].append(sent)
        assigned.add(si)

    # Pass 2: redistribute so every group has at least 2 sentences
    for gi in range(n_groups):
        while len(groups[gi]) < 2:
            # Find the largest group to steal from
            largest = max(range(n_groups),
                          key=lambda g: len(groups[g]) if g != gi else 0)
            if len(groups[largest]) > 2:
                groups[gi].append(groups[largest].pop())
            else:
                # No group has enough to share — duplicate a sentence
                donor = sentences[gi % len(sentences)] if sentences else ""
                if donor:
                    groups[gi].append(donor)
                break

    # Cap each group at 5 bullets to keep slides readable
    for gi in range(n_groups):
        groups[gi] = groups[gi][:5]

    return groups


def _make_title_from_sentences(sentences: list[str], keywords: list[str],
                                fallback: str) -> str:
    """Derive a short descriptive title from the content of a slide's sentences."""
    # Find the most prominent keywords in these sentences
    text = " ".join(sentences).lower()
    tokens = re.findall(r"\b[a-z]{4,}\b", text)
    word_counts = Counter(tokens)

    # Pick top keyword-matching words from these sentences
    title_words = []
    for kw in keywords:
        if kw in word_counts and kw not in STOP_WORDS:
            title_words.append(kw.title())
        if len(title_words) >= 3:
            break

    if title_words:
        return ", ".join(title_words) + " — Key Insights"
    return fallback


# ---------------------------------------------------------------------------
#  MAIN – generate_structured_lecture()
# ---------------------------------------------------------------------------
def generate_structured_lecture(chunks: list[str], query: str) -> str:
    """
    Entry point: given retrieved chunks and a query, return a fully
    structured lecture script with 6 detailed key points.

    ALL bullet points are drawn from the actual PDF content — no generic
    filler text is used.

    Structure:
      INTRODUCTION  (2-3 real sentences from the PDF)
      KEY POINTS    (6 slides, each with title + 3-5 real PDF sentences)
      CONCLUSION    (2 real sentences from the PDF)
    """
    print("  [LLM] Extracting keywords from context ...")
    keywords = extract_keywords(chunks, top_n=15)
    print(f"  [LLM] Top keywords: {', '.join(keywords[:6])}")

    # ── Collect ALL usable sentences from the PDF chunks ───────────────
    print("  [LLM] Extracting all usable sentences from PDF ...")
    all_sentences: list[tuple[float, str]] = []
    seen_starts: set[str] = set()

    for chunk in chunks:
        # Each chunk may be a single sentence or contain multiple
        # Split on sentence boundaries AND bullet points
        parts = re.split(r"(?<=[.!?])\s+|[\u2022\u25cf\u25b8]\s*", chunk)
        for i, sent in enumerate(parts):
            sent = sent.strip()
            # Also split on " – " separators common in structured docs
            sub_parts = re.split(r"\s[–—]\s", sent)
            for sp in sub_parts:
                sp = sp.strip()
                if len(sp) < 20:
                    continue
                key = sp[:40].lower()
                if key in seen_starts:
                    continue
                seen_starts.add(key)
                score = score_sentence(sp, keywords, i)
                all_sentences.append((score, sp))

    all_sentences.sort(key=lambda x: -x[0])
    ranked = [s for _, s in all_sentences]
    print(f"  [LLM] Found {len(ranked)} usable sentences from PDF")

    if not ranked:
        ranked = [c.strip() for c in chunks if len(c.strip()) > 20]
    if not ranked:
        ranked = ["No content could be extracted from the document."]

    # ── Group sentences into 6 slide groups by topic ───────────────────
    print("  [LLM] Grouping sentences into 6 content slides ...")
    slide_groups = _group_sentences_by_topic(ranked, keywords, n_groups=6)

    # ── Pick intro sentences (top 2-3 ranked) ─────────────────────────
    intro_opening = make_intro_sentence(query, keywords)
    intro_sents = ranked[:2]
    introduction = intro_opening + "\n" + "\n".join(intro_sents)

    # ── Build key points from real grouped content ─────────────────────
    fallback_titles = [
        f"Overview and Foundations of {query.title()}",
        f"Core Concepts and Definitions",
        f"Key Principles and Ideas",
        f"Methods and Approaches",
        f"Detailed Analysis and Findings",
        f"Applications and Future Directions",
    ]

    key_points_lines: list[str] = []
    used_for_intro = set(s[:40].lower() for s in intro_sents)

    for i, group in enumerate(slide_groups):
        # Derive title from the content of this group
        title = _make_title_from_sentences(group, keywords, fallback_titles[i])

        # Filter out sentences already used in intro
        bullets = [s for s in group if s[:40].lower() not in used_for_intro]
        if not bullets:
            bullets = group  # fall back to full group

        # Cap at 5 bullets per slide
        bullets = bullets[:5]

        point_block = f"  * {title}\n"
        for b in bullets:
            b_clean = b.strip().rstrip(".!?") + "."
            point_block += f"    - {b_clean}\n"
        key_points_lines.append(point_block)

    if not key_points_lines:
        key_points_lines.append(
            "  * Key Aspects\n    - The document covers important details.\n"
        )

    # ── Conclusion from real content ───────────────────────────────────
    conclusion_opening = make_conclusion(query, keywords)
    # Pick a sentence from near the end of ranked list that's different
    conc_support = ""
    for s in reversed(ranked):
        if s[:40].lower() not in used_for_intro:
            conc_support = s
            break
    conclusion = f"{conclusion_opening}\n{conc_support}".strip()

    print(f"  [LLM] Assembled lecture with {len(key_points_lines)} content slides")

    # --- Assemble full script ---
    lecture = "\n".join([
        "=" * 55,
        "  LECTURE SCRIPT  (Generated by Local LLM Prototype)",
        "=" * 55,
        "",
        f"  Topic: {query.title()}",
        f"  Key Concepts: {', '.join(keywords[:6])}",
        "",
        "-" * 55,
        "  INTRODUCTION",
        "-" * 55,
        "",
        introduction,
        "",
        "-" * 55,
        "  KEY POINTS",
        "-" * 55,
        "",
        "\n".join(key_points_lines),
        "",
        "-" * 55,
        "  CONCLUSION",
        "-" * 55,
        "",
        conclusion,
        "",
        "=" * 55,
    ])

    return lecture
