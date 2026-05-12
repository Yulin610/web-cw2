import io
import unittest
from unittest.mock import patch

from src import main


class MainCliTests(unittest.TestCase):
    def run_cli(self, inputs):
        output = io.StringIO()
        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new=output):
                main.main()
        return output.getvalue()

    def test_print_requires_loaded_index(self):
        output = self.run_cli(["print life", "exit"])
        self.assertIn("Index not loaded. Please use 'load' first.", output)

    def test_find_requires_loaded_index(self):
        output = self.run_cli(["find life love", "exit"])
        self.assertIn("Index not loaded. Please use 'load' first.", output)

    def test_load_file_not_found(self):
        output = io.StringIO()
        with patch("builtins.input", side_effect=["load", "exit"]):
            with patch("sys.stdout", new=output):
                with patch("src.main.load_index", side_effect=FileNotFoundError):
                    main.main()
        self.assertIn("Index file not found", output.getvalue())

    def test_build_and_print_and_find_successfully(self):
        fake_index = {
            "life": {
                "http://example.com": {"freq": 1, "positions": [0]},
            },
            "love": {
                "http://example.com": {"freq": 1, "positions": [1]},
            },
        }

        output = io.StringIO()
        with patch("builtins.input", side_effect=["build", "print life", "find life love", "exit"]):
            with patch("sys.stdout", new=output):
                with patch("src.main.crawl_all_pages", return_value={"http://example.com": "life love"}):
                    with patch("src.main.build_and_save_index", return_value=fake_index):
                        main.main()

        printed = output.getvalue()
        self.assertIn("Index built and saved to", printed)
        self.assertIn("Word: life", printed)
        self.assertIn("matching pages:", printed)
        self.assertIn("http://example.com", printed)

    def test_find_no_matches(self):
        fake_index = {"life": {"http://example.com": {"freq": 1, "positions": [0]}}}

        output = io.StringIO()
        with patch("builtins.input", side_effect=["find unknown", "exit"]):
            with patch("sys.stdout", new=output):
                with patch("src.main.load_index", return_value=fake_index):
                    with patch("src.main.input", side_effect=["load", "find unknown", "exit"]):
                        main.main()

        self.assertIn("No pages found containing all query words.", output.getvalue())

    def test_unknown_and_missing_arguments(self):
        fake_index = {"life": {"http://example.com": {"freq": 1, "positions": [0]}}}
        output = io.StringIO()
        with patch("builtins.input", side_effect=["unknown", "load", "print", "find", "exit"]):
            with patch("sys.stdout", new=output):
                with patch("src.main.load_index", return_value=fake_index):
                    main.main()

        printed = output.getvalue()
        self.assertIn("Unknown command.", printed)
        self.assertIn("Please provide a word to print.", printed)
        self.assertIn("Please provide one or more words to find.", printed)

    def test_build_failure_is_reported(self):
        output = io.StringIO()
        with patch("builtins.input", side_effect=["build", "exit"]):
            with patch("sys.stdout", new=output):
                with patch("src.main.crawl_all_pages", side_effect=RuntimeError("boom")):
                    main.main()

        self.assertIn("Build failed: boom", output.getvalue())

    def test_rank_requires_loaded_index(self):
        output = self.run_cli(["rank life love", "exit"])
        self.assertIn("Index not loaded. Please use 'load' first.", output)

    def test_rank_with_no_arguments(self):
        fake_index = {"life": {"http://example.com": {"freq": 1, "positions": [0]}}}
        output = io.StringIO()
        with patch("builtins.input", side_effect=["load", "rank", "exit"]):
            with patch("sys.stdout", new=output):
                with patch("src.main.load_index", return_value=fake_index):
                    main.main()

        self.assertIn("Please provide one or more words to rank.", output.getvalue())

    def test_rank_successfully(self):
        fake_index = {
            "life": {
                "http://example.com/1": {"freq": 2, "positions": [0, 1]},
                "http://example.com/2": {"freq": 1, "positions": [0]},
            },
        }

        output = io.StringIO()
        with patch("builtins.input", side_effect=["load", "rank life", "exit"]):
            with patch("sys.stdout", new=output):
                with patch("src.main.load_index", return_value=fake_index):
                    main.main()

        printed = output.getvalue()
        self.assertIn("results ranked by TF-IDF relevance:", printed)
        self.assertIn("http://example.com", printed)
        self.assertIn("score:", printed)

    def test_rank_no_results(self):
        fake_index = {"life": {"http://example.com": {"freq": 1, "positions": [0]}}}

        output = io.StringIO()
        with patch("builtins.input", side_effect=["load", "rank unknown", "exit"]):
            with patch("sys.stdout", new=output):
                with patch("src.main.load_index", return_value=fake_index):
                    main.main()

        self.assertIn("No pages found containing any query words.", output.getvalue())

    def test_phrase_requires_loaded_index(self):
        output = self.run_cli(["phrase good life", "exit"])
        self.assertIn("Index not loaded. Please use 'load' first.", output)

    def test_phrase_with_no_arguments(self):
        fake_index = {"life": {"http://example.com": {"freq": 1, "positions": [0]}}}
        output = io.StringIO()
        with patch("builtins.input", side_effect=["load", "phrase", "exit"]):
            with patch("sys.stdout", new=output):
                with patch("src.main.load_index", return_value=fake_index):
                    main.main()

        self.assertIn("Please provide a phrase in quotes.", output.getvalue())

    def test_phrase_successfully(self):
        fake_index = {
            "good": {"http://example.com": {"freq": 1, "positions": [0]}},
            "life": {"http://example.com": {"freq": 1, "positions": [1]}},
        }

        output = io.StringIO()
        with patch("builtins.input", side_effect=["load", 'phrase "good life"', "exit"]):
            with patch("sys.stdout", new=output):
                with patch("src.main.load_index", return_value=fake_index):
                    main.main()

        printed = output.getvalue()
        self.assertIn("pages with exact phrase:", printed)
        self.assertIn("http://example.com", printed)

    def test_phrase_no_results(self):
        fake_index = {
            "good": {"http://example.com": {"freq": 1, "positions": [0]}},
            "life": {"http://example.com": {"freq": 1, "positions": [5]}},
        }

        output = io.StringIO()
        with patch("builtins.input", side_effect=["load", 'phrase "good life"', "exit"]):
            with patch("sys.stdout", new=output):
                with patch("src.main.load_index", return_value=fake_index):
                    main.main()

        self.assertIn("No pages found containing the exact phrase.", output.getvalue())


if __name__ == "__main__":
    unittest.main()
