import unittest

from src.search import find_pages, print_word


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.index = {
            "good": {
                "http://example.com/1": {"freq": 2, "positions": [0, 3]},
                "http://example.com/2": {"freq": 1, "positions": [2]},
            },
            "life": {
                "http://example.com/1": {"freq": 1, "positions": [4]},
            },
            "wisdom": {
                "http://example.com/3": {"freq": 1, "positions": [1]},
            },
        }

    def test_print_existing_word(self):
        output = print_word(self.index, "Good")

        self.assertIn("Word: good", output)
        self.assertIn("http://example.com/1 -> freq: 2", output)
        self.assertIn("positions: [0, 3]", output)

    def test_print_missing_word(self):
        self.assertEqual(print_word(self.index, "missing"), "Word not found")

    def test_print_special_characters_only(self):
        self.assertEqual(print_word(self.index, "!!!"), "Word not found")

    def test_find_single_word(self):
        self.assertEqual(
            find_pages(self.index, ["good"]),
            ["http://example.com/1", "http://example.com/2"],
        )

    def test_find_multiple_words_with_intersection(self):
        self.assertEqual(find_pages(self.index, ["good", "life"]), ["http://example.com/1"])

    def test_find_multiple_words_without_intersection(self):
        self.assertEqual(find_pages(self.index, ["good", "wisdom"]), [])

    def test_find_missing_word(self):
        self.assertEqual(find_pages(self.index, ["good", "unknown"]), [])

    def test_find_empty_query(self):
        self.assertEqual(find_pages(self.index, []), [])

    def test_find_with_punctuation(self):
        self.assertEqual(find_pages(self.index, ["good!!!", "life?"]), ["http://example.com/1"])


if __name__ == "__main__":
    unittest.main()
