import tempfile
import unittest
from pathlib import Path

from src.indexer import build_index, load_index, save_index, tokenize


class IndexerTests(unittest.TestCase):
    def test_tokenize_lowercases_and_ignores_punctuation(self):
        self.assertEqual(tokenize("Good, GOOD! day-2"), ["good", "good", "day", "2"])

    def test_build_index_counts_frequency_and_positions(self):
        url_text = {
            "http://example.com/1": "Good good day",
            "http://example.com/2": "A good example day",
        }

        index = build_index(url_text)

        self.assertEqual(index["good"]["http://example.com/1"]["freq"], 2)
        self.assertEqual(index["good"]["http://example.com/1"]["positions"], [0, 1])
        self.assertEqual(index["good"]["http://example.com/2"]["freq"], 1)
        self.assertEqual(index["day"]["http://example.com/1"]["positions"], [2])
        self.assertEqual(index["day"]["http://example.com/2"]["positions"], [3])

    def test_build_index_is_case_insensitive(self):
        index = build_index({"http://example.com": "Good good GOOD"})

        self.assertEqual(index["good"]["http://example.com"]["freq"], 3)
        self.assertEqual(index["good"]["http://example.com"]["positions"], [0, 1, 2])

    def test_save_and_load_index_preserves_data(self):
        index = build_index({"http://example.com": "hello world hello"})

        with tempfile.TemporaryDirectory() as temporary_directory:
            filepath = Path(temporary_directory) / "index.json"
            save_index(index, filepath)
            loaded = load_index(filepath)

        self.assertEqual(loaded, index)


if __name__ == "__main__":
    unittest.main()
