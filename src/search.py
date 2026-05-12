"""Search helpers for the inverted index."""

from __future__ import annotations

from typing import Dict, List

try:
    from .indexer import InvertedIndex, tokenize
except ImportError:  # Allows running modules directly from src/.
    from indexer import InvertedIndex, tokenize


def print_word(index: InvertedIndex, word: str) -> str:
    """Return formatted details for one word across all pages."""
    tokens = tokenize(word)
    if not tokens:
        return "Word not found"

    normalized = tokens[0]
    postings = index.get(normalized)
    if not postings:
        return "Word not found"

    lines = [f"Word: {normalized}"]
    for url in sorted(postings):
        details = postings[url]
        lines.append(
            f"{url} -> freq: {details['freq']}, positions: {details['positions']}"
        )

    return "\n".join(lines)


def find_pages(index: InvertedIndex, words: List[str]) -> List[str]:
    """Return URLs containing all query words using AND logic."""
    normalized_words: List[str] = []
    for word in words:
        normalized_words.extend(tokenize(word))

    if not normalized_words:
        return []

    candidate_sets = []
    for word in normalized_words:
        postings = index.get(word)
        if not postings:
            return []
        candidate_sets.append(set(postings.keys()))

    result = set.intersection(*candidate_sets)
    return sorted(result)
