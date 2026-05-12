"""Inverted index construction and persistence."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List, TypedDict

WORD_PATTERN = re.compile(r"\b\w+\b")


class Posting(TypedDict):
    """Posting information for one word on one URL."""

    freq: int
    positions: List[int]


InvertedIndex = Dict[str, Dict[str, Posting]]
UrlTextMap = Dict[str, str]


def tokenize(text: str) -> List[str]:
    """Return lowercase alphanumeric tokens from text."""
    return WORD_PATTERN.findall(text.lower())


def build_index(url_text_dict: UrlTextMap) -> InvertedIndex:
    """Build {word: {url: {freq: int, positions: list}}}."""
    index: InvertedIndex = {}

    for url, text in url_text_dict.items():
        words = tokenize(text)
        for position, word in enumerate(words):
            url_postings = index.setdefault(word, {})
            posting = url_postings.setdefault(url, {"freq": 0, "positions": []})
            posting["freq"] += 1
            posting["positions"].append(position)

    return index


def save_index(index: InvertedIndex, filepath: str | Path) -> None:
    """Save an inverted index as UTF-8 JSON."""
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(index, file, ensure_ascii=False, indent=2, sort_keys=True)


def load_index(filepath: str | Path) -> InvertedIndex:
    """Load an inverted index from JSON."""
    path = Path(filepath)

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def build_and_save_index(
    url_text_dict: UrlTextMap,
    filepath: str | Path,
) -> InvertedIndex:
    """Build an index from page text and persist it to disk."""
    index = build_index(url_text_dict)
    save_index(index, filepath)
    return index
