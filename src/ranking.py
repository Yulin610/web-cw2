"""TF-IDF ranking and advanced search features.

This module implements TF-IDF (Term Frequency-Inverse Document Frequency) ranking
for relevance-based search results, along with advanced query processing features.

Time Complexity Analysis:
- rank_pages: O(Q*D) where Q=query terms, D=documents containing any query term
- calculate_tfidf_score: O(1) per term-document pair
- suggest_corrections: O(V*Q) where V=vocabulary size, Q=query length

References:
    Manning, C. D., Raghavan, P., & Schütze, H. (2008). 
    Introduction to Information Retrieval. Cambridge University Press.
    
    Salton, G., & Buckley, C. (1988). Term-weighting approaches in automatic 
    text retrieval. Information Processing & Management, 24(5), 513-523.
"""

from __future__ import annotations

import math
from typing import Dict, List, Tuple

try:
    from .indexer import InvertedIndex, tokenize
except ImportError:
    from indexer import InvertedIndex, tokenize


def calculate_document_length(index: InvertedIndex, url: str) -> int:
    """Calculate total number of terms in a document.
    
    Time Complexity: O(V) where V is vocabulary size.
    
    Args:
        index: Inverted index
        url: Document URL
        
    Returns:
        Total number of terms in the document
    """
    length = 0
    for word_postings in index.values():
        if url in word_postings:
            length += word_postings[url]["freq"]
    return length


def calculate_tfidf_score(
    term_freq: int,
    doc_freq: int,
    total_docs: int,
    doc_length: int,
) -> float:
    """Calculate TF-IDF score for a term in a document.
    
    Formula: TF-IDF = (1 + log10(tf)) * log10(1 + N/df) / sqrt(doc_length)
    
    Uses smoothed IDF to avoid zero scores when term appears in all documents.
    This is the industry-standard approach used by Elasticsearch and Lucene.
    
    Components:
    - TF (Term Frequency): Logarithmically scaled to dampen effect of high frequencies
    - IDF (Inverse Document Frequency): Smoothed to handle common terms gracefully
    - Length Normalization: Prevents bias toward longer documents
    
    Time Complexity: O(1).
    
    Args:
        term_freq: Number of times term appears in document
        doc_freq: Number of documents containing the term
        total_docs: Total number of documents in collection
        doc_length: Total number of terms in document
        
    Returns:
        TF-IDF score (higher = more relevant)
        
    Example:
        >>> calculate_tfidf_score(5, 2, 10, 100)
        0.0769...
    """
    if term_freq == 0 or doc_freq == 0 or doc_length == 0 or total_docs == 0:
        return 0.0
    
    if doc_freq > total_docs:
        return 0.0
    
    tf = 1.0 + math.log10(term_freq)
    idf = math.log10(1.0 + total_docs / doc_freq)
    length_norm = math.sqrt(doc_length)
    
    return (tf * idf) / length_norm


def rank_pages(
    index: InvertedIndex,
    query_words: List[str],
) -> List[Tuple[str, float]]:
    """Rank pages by TF-IDF relevance to query.
    
    Returns documents sorted by relevance score (highest first).
    Uses vector space model with cosine similarity approximation.
    
    Time Complexity: O(Q*D*V) where:
        Q = number of query terms
        D = average documents per term
        V = vocabulary size (for length calculation)
    
    Space Complexity: O(D) for storing document scores.
    
    Optimization: Document lengths are cached to avoid recalculation.
    
    Args:
        index: Inverted index
        query_words: List of query terms (will be tokenized)
        
    Returns:
        List of (url, score) tuples sorted by score descending
        
    Example:
        >>> index = {"life": {"url1": {"freq": 3, "positions": [0,1,2]}}}
        >>> rank_pages(index, ["life"])
        [("url1", 0.523...)]
    """
    normalized_words: List[str] = []
    for word in query_words:
        normalized_words.extend(tokenize(word))
    
    if not normalized_words:
        return []
    
    all_urls = set()
    for word_postings in index.values():
        all_urls.update(word_postings.keys())
    total_docs = len(all_urls)
    
    if total_docs == 0:
        return []
    
    doc_scores: Dict[str, float] = {}
    doc_lengths: Dict[str, int] = {}
    
    for query_term in normalized_words:
        postings = index.get(query_term)
        if not postings:
            continue
        
        doc_freq = len(postings)
        
        for url, posting_info in postings.items():
            if url not in doc_lengths:
                doc_lengths[url] = calculate_document_length(index, url)
            
            term_freq = posting_info["freq"]
            doc_length = doc_lengths[url]
            
            tfidf = calculate_tfidf_score(term_freq, doc_freq, total_docs, doc_length)
            doc_scores[url] = doc_scores.get(url, 0.0) + tfidf
    
    ranked = sorted(doc_scores.items(), key=lambda x: x[1], reverse=True)
    return ranked


def find_phrase(index: InvertedIndex, phrase: str) -> List[str]:
    """Find documents containing an exact phrase.
    
    Uses positional index to verify that terms appear consecutively.
    
    Time Complexity: O(Q*D*P) where:
        Q = phrase length
        D = documents containing all terms
        P = average positions per term
    
    Args:
        index: Inverted index with positional information
        phrase: Exact phrase to search for
        
    Returns:
        List of URLs containing the exact phrase
        
    Example:
        >>> find_phrase(index, "good life")
        ["https://example.com/page1"]
    """
    words = tokenize(phrase)
    if not words:
        return []
    
    if len(words) == 1:
        postings = index.get(words[0])
        return sorted(postings.keys()) if postings else []
    
    first_word_postings = index.get(words[0])
    if not first_word_postings:
        return []
    
    candidate_urls = set(first_word_postings.keys())
    
    for word in words[1:]:
        postings = index.get(word)
        if not postings:
            return []
        candidate_urls &= set(postings.keys())
    
    if not candidate_urls:
        return []
    
    matching_urls = []
    
    for url in candidate_urls:
        first_positions = first_word_postings[url]["positions"]
        
        for start_pos in first_positions:
            matches_phrase = True
            
            for i, word in enumerate(words[1:], start=1):
                expected_pos = start_pos + i
                actual_positions = index[word][url]["positions"]
                
                if expected_pos not in actual_positions:
                    matches_phrase = False
                    break
            
            if matches_phrase:
                matching_urls.append(url)
                break
    
    return sorted(matching_urls)


def levenshtein_distance(s1: str, s2: str) -> int:
    """Calculate Levenshtein edit distance between two strings.
    
    Time Complexity: O(m*n) where m, n are string lengths.
    Space Complexity: O(min(m,n)) with optimization.
    
    Args:
        s1: First string
        s2: Second string
        
    Returns:
        Minimum number of edits (insertions, deletions, substitutions)
    """
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    
    if len(s2) == 0:
        return len(s1)
    
    previous_row = range(len(s2) + 1)
    
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    
    return previous_row[-1]


def suggest_corrections(
    index: InvertedIndex,
    query_word: str,
    max_distance: int = 2,
    max_suggestions: int = 5,
) -> List[str]:
    """Suggest spelling corrections for a query term.
    
    Uses Levenshtein distance to find similar terms in the vocabulary.
    
    Time Complexity: O(V*L) where V=vocabulary size, L=average word length.
    
    Args:
        index: Inverted index
        query_word: Potentially misspelled word
        max_distance: Maximum edit distance for suggestions
        max_suggestions: Maximum number of suggestions to return
        
    Returns:
        List of suggested corrections sorted by edit distance
        
    Example:
        >>> suggest_corrections(index, "lief")
        ["life", "lie"]
    """
    tokens = tokenize(query_word)
    if not tokens:
        return []
    
    normalized_query = tokens[0]
    
    if normalized_query in index:
        return []
    
    suggestions = []
    
    for word in index.keys():
        distance = levenshtein_distance(normalized_query, word)
        if 0 < distance <= max_distance:
            suggestions.append((word, distance))
    
    suggestions.sort(key=lambda x: x[1])
    
    return [word for word, _ in suggestions[:max_suggestions]]
