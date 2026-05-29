"""Search helpers for the inverted index.

This module provides basic search operations (print, find) and integrates
with the ranking module for advanced TF-IDF based relevance ranking.

Time Complexity Analysis:
- print_word: O(D) where D is the number of documents containing the word
- find_pages: O(Q*D) where Q is query length, D is documents per term
- find_pages_ranked: O(Q*D*V) where V is vocabulary size (for TF-IDF calculation)
"""

from __future__ import annotations

from typing import Dict, List, Tuple

try:
    from .indexer import InvertedIndex, tokenize
    from .ranking import rank_pages, find_phrase, suggest_corrections
except ImportError:
    from indexer import InvertedIndex, tokenize
    from ranking import rank_pages, find_phrase, suggest_corrections


def print_word(index: InvertedIndex, word: str) -> str:
    """Return formatted details for one word across all pages.
    
    Time Complexity: O(D) where D is the number of documents containing the word.
    
    Args:
        index: Inverted index
        word: Word to look up (will be normalized)
        
    Returns:
        Formatted string with word statistics across all documents
    """
    tokens = tokenize(word)
    if not tokens:
        return "Word not found"

    normalized = tokens[0]
    postings = index.get(normalized)
    if not postings:
        suggestions = suggest_corrections(index, word)
        if suggestions:
            return f"Word not found. Did you mean: {', '.join(suggestions)}?"
        return "Word not found"

    lines = [f"Word: {normalized}"]
    for url in sorted(postings):
        details = postings[url]
        lines.append(
            f"{url} -> freq: {details['freq']}, positions: {details['positions']}"
        )

    return "\n".join(lines)


def find_pages(index: InvertedIndex, words: List[str]) -> List[str]:
    """Return URLs containing all query words using AND logic.
    
    Time Complexity: O(Q*D) where Q is query length, D is avg documents per term.
    Space Complexity: O(D) for storing candidate sets.
    
    Args:
        index: Inverted index
        words: List of query words
        
    Returns:
        Sorted list of URLs containing all query words
    """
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


def find_pages_ranked(
    index: InvertedIndex, 
    words: List[str],
    top_k: int = 10
) -> List[Tuple[str, float]]:
    """Return top-k URLs ranked by TF-IDF relevance.
    
    Uses TF-IDF scoring to rank documents by relevance to the query.
    More relevant documents (with higher term frequencies and rarer terms) 
    are ranked higher.
    
    Time Complexity: O(Q*D*V) where:
        Q = query length
        D = documents containing query terms
        V = vocabulary size (for document length calculation)
    
    Args:
        index: Inverted index
        words: List of query words
        top_k: Maximum number of results to return
        
    Returns:
        List of (url, score) tuples sorted by relevance (highest first)
        
    Example:
        >>> results = find_pages_ranked(index, ["life", "inspiration"], top_k=5)
        >>> for url, score in results:
        ...     print(f"{url}: {score:.4f}")
    """
    ranked_results = rank_pages(index, words)
    return ranked_results[:top_k]
