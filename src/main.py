"""Command-line entry point for the search engine."""

from __future__ import annotations

from pathlib import Path

try:
    from .crawler import crawl_all_pages
    from .indexer import build_and_save_index, load_index
    from .search import find_pages, print_word
except ImportError:  # Allows `python src/main.py` from the project root.
    from crawler import crawl_all_pages
    from indexer import build_and_save_index, load_index
    from search import find_pages, print_word

INDEX_PATH = Path(__file__).resolve().parent.parent / "data" / "index.json"


def main() -> None:
    """Run the interactive command loop."""
    index = None

    print("Simple Search Engine CLI")
    print("Available commands: build, load, print <word>, find <words...>, exit")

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
                url_text_dict = crawl_all_pages()
                index = build_and_save_index(url_text_dict, INDEX_PATH)
                print(f"Index built and saved to {INDEX_PATH}")
            except Exception as exc:  # pragma: no cover - defensive CLI branch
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
                print("Matching pages:")
                for url in matches:
                    print(url)
            else:
                print("No pages found containing all query words.")
            continue

        print("Unknown command.")


if __name__ == "__main__":
    main()
