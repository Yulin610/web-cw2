# CW2 Python Search Engine

## Project overview

This project is a small Python command-line search engine built for the coursework website [quotes.toscrape.com](https://quotes.toscrape.com/). It crawls the paginated quote pages, extracts visible page text, builds a case-insensitive inverted index, saves the index as JSON, and supports interactive search commands.

Development was split into four milestones (see Git history): crawler, indexer with persistence, CLI, then tests and documentation.

## Features

- Crawls all pages starting from `https://quotes.toscrape.com/`
- Follows pagination until there is no next page
- Enforces a politeness window of at least 6 seconds between crawl requests
- Builds an inverted index in the format:
  - `{word: {url: {freq: int, positions: list[int]}}}`
- Supports command-line commands:
  - `build`
  - `load`
  - `print <word>`
  - `find <words...>`
  - `exit`
- Includes automated unit tests for crawler, indexer, search logic, and the CLI

## Environment and installation

### Requirements

- Python 3.10+ recommended
- Internet connection for the `build` command

### Install dependencies

```bash
pip install -r requirements.txt
```

## Project structure

```text
cw2/
├── src/
│   ├── crawler.py
│   ├── indexer.py
│   ├── main.py
│   └── search.py
├── tests/
│   ├── test_crawler.py
│   ├── test_indexer.py
│   ├── test_search.py
│   └── test_main.py
├── data/
│   └── index.json
├── requirements.txt
├── README.md
├── MANUAL_TESTING.md
└── VIDEO_SCRIPT.md
```

## Module summary

- `src/crawler.py`: Crawls the site, follows next-page links, extracts visible text, and handles request errors.
- `src/indexer.py`: Tokenizes text, builds the inverted index, and saves/loads JSON files.
- `src/search.py`: Implements `print` and `find` search operations.
- `src/main.py`: Interactive command-line interface.

## Usage

Start the program from the project root:

```bash
python src/main.py
```

Then use the commands below.

### 1. Build the index

```text
> build
Index built and saved to .../data/index.json
```

### 2. Load the index

```text
> load
Index loaded from .../data/index.json
```

### 3. Print a word

```text
> print life
Word: life
https://quotes.toscrape.com/ -> freq: 2, positions: [1, 9]
https://quotes.toscrape.com/page/2/ -> freq: 1, positions: [4]
```

### 4. Find pages containing all words

```text
> find life inspiration
Matching pages:
https://quotes.toscrape.com/
```

### 5. Error example before loading

```text
> print life
Index not loaded. Please use 'load' first.
```

## Running tests

Run with pytest:

```bash
python -m pytest tests/ --cov=src --cov-report=term-missing
```

Or run with unittest:

```bash
python -m unittest discover -s tests
```

## Notes on implementation

- Words are extracted with a regular expression and normalized to lowercase.
- Punctuation is ignored during tokenization.
- Multi-word search uses AND logic by intersecting the URL sets for each word.
- The crawler waits at least 6 seconds between consecutive page requests.

## Submission checklist

- GitHub repository
- `data/index.json`
- 5-minute video link

## Author

- Name: Yulin Lu
- Student ID: 201690962
