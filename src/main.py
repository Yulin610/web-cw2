"""Command-line entry point for the search engine.

This module provides an interactive CLI with support for:
- Basic search (find) with AND logic
- Ranked search (rank) with TF-IDF scoring
- Phrase search (phrase) for exact matches
- Word lookup (print) with spelling suggestions
- Index building and loading

Time Complexity:
- build: O(N*M) where N=pages, M=avg page length
- load: O(K) where K=index size
- print: O(D) where D=documents containing word
- find: O(Q*D) where Q=query length
- rank: O(Q*D*V) where V=vocabulary size
- phrase: O(Q*D*P) where P=avg positions per term
"""

from __future__ import annotations

from pathlib import Path

try:
    from .crawler import crawl_all_pages
    from .indexer import build_and_save_index, load_index
    from .search import find_pages, find_pages_ranked, print_word
    from .ranking import find_phrase
except ImportError:
    from crawler import crawl_all_pages
    from indexer import build_and_save_index, load_index
    from search import find_pages, find_pages_ranked, print_word
    from ranking import find_phrase

INDEX_PATH = Path(__file__).resolve().parent.parent / "data" / "index.json"


def main() -> None:
    """Run the interactive command loop with advanced search features."""
    index = None

    print("Advanced Search Engine CLI")
    print("Commands:")
    print("  build              - Crawl website and build index")
    print("  load               - Load index from file")
    print("  print <word>       - Show word statistics with spelling suggestions")
    print("  find <words...>    - Find pages containing all words (AND logic)")
    print("  rank <words...>    - Find and rank pages by TF-IDF relevance")
    print("  phrase \"<phrase>\"  - Find exact phrase matches")
    print("  exit               - Exit the program")

    while True:
        raw_command = input("> ").strip()
        if not raw_command:
            continue

        parts = raw_command.split()
        command = parts[0].lower()
        arguments = parts[1:]

        if command == "exit":
            print("Goodbye.")
            break

        if command == "build":
            try:
                print("Crawling website (this may take a while due to politeness delay)...")
                url_text_dict = crawl_all_pages()
                index = build_and_save_index(url_text_dict, INDEX_PATH)
                print(f"Index built and saved to {INDEX_PATH}")
                print(f"Indexed {len(url_text_dict)} pages")
            except Exception as exc:
                print(f"Build failed: {exc}")
            continue

        if command == "load":
            try:
                index = load_index(INDEX_PATH)
                print(f"Index loaded from {INDEX_PATH}")
            except FileNotFoundError:
                print(f"Index file not found: {INDEX_PATH}")
            continue

        if command == "print":
            if index is None:
                print("Index not loaded. Please use 'load' first.")
                continue
            if not arguments:
                print("Please provide a word to print.")
                continue
            print(print_word(index, arguments[0]))
            continue

        if command == "find":
            if index is None:
                print("Index not loaded. Please use 'load' first.")
                continue
            if not arguments:
                print("Please provide one or more words to find.")
                continue
            matches = find_pages(index, arguments)
            if matches:
                print(f"Found {len(matches)} matching pages:")
                for url in matches:
                    print(url)
            else:
                print("No pages found containing all query words.")
            continue

        if command == "rank":
            if index is None:
                print("Index not loaded. Please use 'load' first.")
                continue
            if not arguments:
                print("Please provide one or more words to rank.")
                continue
            ranked_results = find_pages_ranked(index, arguments, top_k=10)
            if ranked_results:
                print(f"Top {len(ranked_results)} results ranked by TF-IDF relevance:")
                for i, (url, score) in enumerate(ranked_results, 1):
                    print(f"{i}. {url} (score: {score:.4f})")
            else:
                print("No pages found containing any query words.")
            continue

        if command == "phrase":
            if index is None:
                print("Index not loaded. Please use 'load' first.")
                continue
            if not arguments:
                print("Please provide a phrase in quotes.")
                continue
            phrase_text = " ".join(arguments).strip('"').strip("'")
            matches = find_phrase(index, phrase_text)
            if matches:
                print(f"Found {len(matches)} pages with exact phrase:")
                for url in matches:
                    print(url)
            else:
                print("No pages found containing the exact phrase.")
            continue

        print("Unknown command. Type 'exit' to quit or try: build, load, print, find, rank, phrase")


if __name__ == "__main__":
    main()
