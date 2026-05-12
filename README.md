# CW2 Python Search Engine

## Current iteration: Phase 3 — Command-line interface

Interactive CLI: `build`, `load`, `print <word>`, `find <words...>`, `exit`.

### Completed phases

1. **Crawler** (`src/crawler.py`): paginated crawl of [quotes.toscrape.com](https://quotes.toscrape.com/), visible text extraction, politeness delay, retries on request errors.

2. **Indexer** (`src/indexer.py`): tokenization, inverted index, JSON persistence.

3. **Search + CLI** (`src/search.py`, `src/main.py`): word lookup with frequencies and positions, multi-word AND search, interactive loop with guards when the index is not loaded.

### Setup

```bash
pip install -r requirements.txt
```

### Run

```bash
python src/main.py
```

The next phase will add automated tests, expanded documentation, and a checked-in sample index file.
