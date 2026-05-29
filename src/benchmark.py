"""Performance benchmarking module for search engine operations.

This module provides tools to measure and analyze the performance of key
search engine operations including indexing, searching, and ranking.

Benchmarks help demonstrate algorithmic optimization and provide empirical
evidence of time complexity characteristics.
"""

from __future__ import annotations

import time
from typing import Callable, Dict, List, Any
from pathlib import Path

try:
    from .indexer import build_index, tokenize
    from .search import find_pages, find_pages_ranked
    from .ranking import rank_pages, find_phrase
except ImportError:
    from indexer import build_index, tokenize
    from search import find_pages, find_pages_ranked
    from ranking import rank_pages, find_phrase


def benchmark_function(
    func: Callable,
    *args: Any,
    iterations: int = 100,
    **kwargs: Any
) -> Dict[str, float]:
    """Benchmark a function over multiple iterations.
    
    Args:
        func: Function to benchmark
        *args: Positional arguments for the function
        iterations: Number of times to run the function
        **kwargs: Keyword arguments for the function
        
    Returns:
        Dictionary with timing statistics (min, max, avg, total)
    """
    times = []
    
    for _ in range(iterations):
        start = time.perf_counter()
        func(*args, **kwargs)
        end = time.perf_counter()
        times.append(end - start)
    
    return {
        "min_ms": min(times) * 1000,
        "max_ms": max(times) * 1000,
        "avg_ms": (sum(times) / len(times)) * 1000,
        "total_ms": sum(times) * 1000,
        "iterations": iterations,
    }


def benchmark_indexing(url_text_dict: Dict[str, str]) -> Dict[str, Any]:
    """Benchmark index building performance.
    
    Measures:
    - Total indexing time
    - Time per document
    - Vocabulary size
    - Total terms indexed
    
    Args:
        url_text_dict: Mapping of URLs to text content
        
    Returns:
        Dictionary with benchmark results
    """
    start = time.perf_counter()
    index = build_index(url_text_dict)
    end = time.perf_counter()
    
    total_time = (end - start) * 1000
    num_docs = len(url_text_dict)
    vocab_size = len(index)
    
    total_terms = sum(
        sum(posting["freq"] for posting in postings.values())
        for postings in index.values()
    )
    
    return {
        "total_time_ms": total_time,
        "time_per_doc_ms": total_time / num_docs if num_docs > 0 else 0,
        "num_documents": num_docs,
        "vocabulary_size": vocab_size,
        "total_terms": total_terms,
        "terms_per_second": (total_terms / (total_time / 1000)) if total_time > 0 else 0,
    }


def benchmark_search(index: Dict, query_words: List[str], iterations: int = 100) -> Dict[str, Any]:
    """Benchmark search operations.
    
    Compares performance of:
    - Basic AND search (find_pages)
    - TF-IDF ranked search (find_pages_ranked)
    - Phrase search (find_phrase)
    
    Args:
        index: Inverted index
        query_words: List of query terms
        iterations: Number of benchmark iterations
        
    Returns:
        Dictionary with benchmark results for each search type
    """
    results = {}
    
    basic_search_stats = benchmark_function(find_pages, index, query_words, iterations=iterations)
    results["basic_search"] = basic_search_stats
    
    ranked_search_stats = benchmark_function(find_pages_ranked, index, query_words, iterations=iterations)
    results["ranked_search"] = ranked_search_stats
    
    phrase = " ".join(query_words)
    phrase_search_stats = benchmark_function(find_phrase, index, phrase, iterations=iterations)
    results["phrase_search"] = phrase_search_stats
    
    return results


def run_comprehensive_benchmark(index: Dict, url_text_dict: Dict[str, str]) -> str:
    """Run comprehensive performance benchmarks and return formatted report.
    
    Args:
        index: Inverted index
        url_text_dict: Original URL to text mapping
        
    Returns:
        Formatted benchmark report as string
    """
    report_lines = ["=" * 70]
    report_lines.append("SEARCH ENGINE PERFORMANCE BENCHMARK REPORT")
    report_lines.append("=" * 70)
    report_lines.append("")
    
    report_lines.append("1. INDEXING PERFORMANCE")
    report_lines.append("-" * 70)
    indexing_results = benchmark_indexing(url_text_dict)
    report_lines.append(f"Total indexing time:     {indexing_results['total_time_ms']:.2f} ms")
    report_lines.append(f"Time per document:       {indexing_results['time_per_doc_ms']:.2f} ms")
    report_lines.append(f"Number of documents:     {indexing_results['num_documents']}")
    report_lines.append(f"Vocabulary size:         {indexing_results['vocabulary_size']} unique terms")
    report_lines.append(f"Total terms indexed:     {indexing_results['total_terms']}")
    report_lines.append(f"Indexing throughput:     {indexing_results['terms_per_second']:.0f} terms/second")
    report_lines.append("")
    
    test_queries = [
        ["life"],
        ["life", "love"],
        ["inspiration", "wisdom"],
    ]
    
    report_lines.append("2. SEARCH PERFORMANCE (100 iterations per query)")
    report_lines.append("-" * 70)
    
    for query in test_queries:
        report_lines.append(f"\nQuery: {' '.join(query)}")
        search_results = benchmark_search(index, query, iterations=100)
        
        report_lines.append(f"  Basic AND search:      {search_results['basic_search']['avg_ms']:.3f} ms avg")
        report_lines.append(f"  TF-IDF ranked search:  {search_results['ranked_search']['avg_ms']:.3f} ms avg")
        report_lines.append(f"  Phrase search:         {search_results['phrase_search']['avg_ms']:.3f} ms avg")
    
    report_lines.append("")
    report_lines.append("3. COMPLEXITY ANALYSIS")
    report_lines.append("-" * 70)
    report_lines.append("Indexing:        O(N*M) where N=docs, M=avg doc length")
    report_lines.append("Basic search:    O(Q*D) where Q=query terms, D=docs per term")
    report_lines.append("Ranked search:   O(Q*D*V) where V=vocabulary size")
    report_lines.append("Phrase search:   O(Q*D*P) where P=avg positions per term")
    report_lines.append("")
    report_lines.append("=" * 70)
    
    return "\n".join(report_lines)


if __name__ == "__main__":
    from indexer import load_index
    
    index_path = Path(__file__).parent.parent / "data" / "index.json"
    
    try:
        index = load_index(index_path)
        
        url_text_dict = {}
        for word_postings in index.values():
            for url in word_postings.keys():
                if url not in url_text_dict:
                    url_text_dict[url] = ""
        
        report = run_comprehensive_benchmark(index, url_text_dict)
        print(report)
        
        output_path = Path(__file__).parent.parent / "PERFORMANCE_REPORT.md"
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("# Search Engine Performance Benchmark Report\n\n")
            f.write("```\n")
            f.write(report)
            f.write("\n```\n")
        
        print(f"\nReport saved to: {output_path}")
        
    except FileNotFoundError:
        print("Index file not found. Please run 'build' command first.")
