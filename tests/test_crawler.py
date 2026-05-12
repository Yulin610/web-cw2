import unittest
from unittest.mock import Mock, patch

import requests

from src import crawler


class CrawlerTests(unittest.TestCase):
    def test_crawl_all_pages_follows_next_links_until_end(self):
        first_html = (
            "<html><body><div>Page One Text</div>"
            '<li class="next"><a href="/page/2/">Next</a></li>'
            "</body></html>"
        )
        second_html = "<html><body><div>Page Two Text</div></body></html>"

        with patch("src.crawler.fetch_page", side_effect=[first_html, second_html]):
            with patch("src.crawler.time.sleep") as mocked_sleep:
                result = crawler.crawl_all_pages("https://quotes.toscrape.com/")

        self.assertEqual(
            list(result.keys()),
            [
                "https://quotes.toscrape.com/",
                "https://quotes.toscrape.com/page/2/",
            ],
        )
        self.assertIn("Page One Text", result["https://quotes.toscrape.com/"])
        self.assertIn(
            "Page Two Text", result["https://quotes.toscrape.com/page/2/"]
        )
        mocked_sleep.assert_called_once_with(crawler.POLITENESS_DELAY_SECONDS)

    def test_fetch_page_retries_after_request_exception(self):
        successful_response = Mock()
        successful_response.text = "<html>ok</html>"
        successful_response.raise_for_status.return_value = None

        with patch(
            "src.crawler.requests.get",
            side_effect=[
                requests.exceptions.RequestException("temporary failure"),
                successful_response,
            ],
        ):
            with patch("src.crawler.time.sleep") as mocked_sleep:
                result = crawler.fetch_page("https://quotes.toscrape.com/")

        self.assertEqual(result, "<html>ok</html>")
        mocked_sleep.assert_called_once_with(crawler.POLITENESS_DELAY_SECONDS)

    def test_fetch_page_raises_after_exhausting_retries(self):
        with patch(
            "src.crawler.requests.get",
            side_effect=requests.exceptions.RequestException("down"),
        ):
            with patch("src.crawler.time.sleep") as mocked_sleep:
                with self.assertRaises(requests.exceptions.RequestException):
                    crawler.fetch_page("https://quotes.toscrape.com/", retries=1)

        self.assertEqual(mocked_sleep.call_count, 1)


if __name__ == "__main__":
    unittest.main()
