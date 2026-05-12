# CW2 Python Search Engine

## Current iteration: Phase 2 — Indexing and persistence

This milestone adds an inverted index over crawled page text and JSON save/load helpers.

### Completed phases

1. **Crawler** (`src/crawler.py`): paginated crawl of [quotes.toscrape.com](https://quotes.toscrape.com/), visible text extraction, politeness delay, retries on request errors.

2. **Indexer** (`src/indexer.py`): tokenization, `{word: {url: {freq, positions}}}` structure, `save_index` / `load_index` / `build_and_save_index`.

### Setup

```bash
pip install -r requirements.txt
```

### Library usage

```python
from src.crawler import crawl_all_pages
from src.indexer import build_and_save_index

pages = crawl_all_pages()
build_and_save_index(pages, "data/index.json")
```

The next phase will add a command-line interface and search helpers.
