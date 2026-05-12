# CW2 Python Search Engine

## Current iteration: Phase 1 — Crawler

This milestone adds the crawler for [quotes.toscrape.com](https://quotes.toscrape.com/). It follows pagination, extracts visible text, and enforces a politeness delay between requests.

### Setup

```bash
pip install -r requirements.txt
```

### Usage (library)

From the project root, with `PYTHONPATH` including the project directory, you can call `crawl_all_pages()` from `src.crawler` to obtain a mapping of URL to plain text.

Later phases will add inverted-index construction, JSON persistence, and a command-line interface.
