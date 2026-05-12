"""Crawler for quotes.toscrape.com.

The crawler follows the site's pagination, extracts visible page text, and
returns a mapping of URL to plain text. It uses a fixed politeness delay before
requests after the first one so consecutive requests are at least six seconds
apart during a real crawl.
"""

from __future__ import annotations

import time
from typing import Dict, Optional
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://quotes.toscrape.com/"
POLITENESS_DELAY_SECONDS = 6
REQUEST_TIMEOUT_SECONDS = 10
MAX_RETRIES = 2


def fetch_page(url: str, retries: int = MAX_RETRIES) -> str:
    """Fetch one page and return its HTML.

    Raises:
        requests.exceptions.RequestException: If all attempts fail.
    """
    last_error: Optional[requests.exceptions.RequestException] = None

    for attempt in range(retries + 1):
        try:
            response = requests.get(url, timeout=REQUEST_TIMEOUT_SECONDS)
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException as exc:
            last_error = exc
            if attempt < retries:
                time.sleep(POLITENESS_DELAY_SECONDS)

    raise last_error if last_error is not None else requests.exceptions.RequestException(
        f"Failed to fetch {url}"
    )


def extract_visible_text(html: str) -> str:
    """Extract visible text from HTML."""
    soup = BeautifulSoup(html, "html.parser")

    for element in soup(["script", "style", "noscript"]):
        element.decompose()

    return soup.get_text(separator=" ", strip=True)


def find_next_url(html: str, current_url: str) -> Optional[str]:
    """Return the absolute URL for the next page, or None at the last page."""
    soup = BeautifulSoup(html, "html.parser")
    next_link = soup.select_one("li.next a")

    if next_link is None or not next_link.get("href"):
        return None

    return urljoin(current_url, next_link["href"])


def crawl_all_pages(start_url: str = BASE_URL) -> Dict[str, str]:
    """Crawl all paginated quote pages and return {url: plain_text}."""
    pages: Dict[str, str] = {}
    current_url: Optional[str] = start_url
    is_first_request = True

    while current_url:
        if not is_first_request:
            time.sleep(POLITENESS_DELAY_SECONDS)

        html = fetch_page(current_url)
        pages[current_url] = extract_visible_text(html)
        current_url = find_next_url(html, current_url)
        is_first_request = False

    return pages
