# 5-Minute Video Script and AI Critical Reflection

## 0:00-2:00 — Functionality Demonstration
Hello, this is my coursework two Python search engine project. The target website is quotes dot to scrape dot com, which is designed for web scraping practice.

First, I start the command-line tool by running:

```bash
python src/main.py
```

Before loading the index, I demonstrate an edge case. I type:

```text
print life
```

The program correctly says: `Index not loaded. Please use 'load' first.` This shows that the command-line interface protects search commands from running without an index in memory.

Next, I run:

```text
build
```

This command crawls the quote website, follows the next-page links, extracts visible text, builds the inverted index, and saves it into `data/index.json`. The crawler uses `requests` and `BeautifulSoup4`, and it includes a six-second politeness delay between page requests.

After the index has been saved, I run:

```text
load
```

This loads the JSON index into memory.

Now I demonstrate the `print` command:

```text
print life
```

The program prints each URL where the word appears, plus its frequency and word positions.

Next, I demonstrate multi-word search with AND logic:

```text
find life love
```

The result only includes pages that contain both query words.

Finally, I show a missing-word boundary case:

```text
find completelymissingword
```

The program returns no matching pages, which is the expected result.

## 2:00-3:30 — Code Explanation
The most important data structure is the inverted index. It is a nested dictionary in this format:

```python
{
    "word": {
        "page_url": {
            "freq": 3,
            "positions": [4, 23, 45]
        }
    }
}
```

I chose this structure because it gives fast access from a word to all pages containing that word. The nested page dictionary also stores frequency and positions, which makes the `print` command easy to implement.

The crawler starts from `https://quotes.toscrape.com/`. In each page, it extracts visible text using BeautifulSoup. Then it looks for the `li.next a` link. If that link exists, the crawler builds the next absolute URL and continues. If there is no next link, the crawl stops.

The indexer uses a regular expression:

```python
re.findall(r"\b\w+\b", text.lower())
```

This means all words are lowercased, so `Good` and `good` are treated as the same word. Punctuation is ignored.

The search module implements two operations. `print_word` displays all postings for one word. `find_pages` converts each query word into a set of URLs and then intersects these sets. This implements multi-word AND search.

## 3:30-4:00 — Test Demonstration
To test the project, I run:

```bash
python -m pytest tests/ --cov=src --cov-report=term-missing
```

The crawler tests use `unittest.mock` to replace real HTTP requests with fake HTML pages. This allows the test suite to verify pagination, stopping at the final page, retry behavior, and the six-second sleep call without waiting in real time.

The indexer tests check case-insensitive tokenization, word frequency, word positions, and JSON save/load consistency.

The search tests check existing words, missing words, empty queries, punctuation, single-word search, and multi-word AND search.

## 4:00-4:30 — Git Commit History
Here I show the Git history with:

```bash
git log --oneline
```

My intended development process is incremental. First, I add the crawler. Second, I add the index builder and JSON persistence. Third, I add the command-line interface. Finally, I add tests and documentation. This commit history demonstrates that the project was developed step by step rather than as one unstructured change.

## 4:30-5:00 — AI Critical Reflection
I used AI tools such as ChatGPT and GitHub Copilot to support this project. For example, AI helped me draft the initial crawler structure using `requests` and `BeautifulSoup4`, and it helped explain how an inverted index should map words to URLs, frequencies, and positions.

However, AI output still needed critical checking. One possible mistake was to build a simpler index that only stored word frequencies but not positions. I identified this by comparing the generated structure with the coursework requirement, then corrected the index so each posting includes both `freq` and `positions`.

Another issue was testing the six-second crawl delay. A naive AI-generated test might actually wait six seconds, making the test suite slow. I fixed this by mocking `time.sleep` and checking that it was called with the correct value.

In terms of quality, AI-generated code was readable and gave me a useful starting point, but correctness depended on manual review. I had to check edge cases such as missing words, punctuation-only input, unloaded indexes, and pagination termination.

Using AI improved my learning when I treated it as a tutor and code reviewer, not as a replacement for understanding. The main challenge was debugging and validating AI suggestions, especially when the code looked plausible but did not exactly match the specification. My balance was to ask AI for drafts, then verify the behavior with tests and adjust the implementation myself.
