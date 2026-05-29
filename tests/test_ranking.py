import unittest
from unittest.mock import Mock

from src.ranking import (
    calculate_tfidf_score,
    rank_pages,
    find_phrase,
    levenshtein_distance,
    suggest_corrections,
    calculate_document_length,
)


class RankingTests(unittest.TestCase):
    def setUp(self):
        self.index = {
            "good": {
                "http://example.com/1": {"freq": 2, "positions": [0, 3]},
                "http://example.com/2": {"freq": 1, "positions": [2]},
            },
            "life": {
                "http://example.com/1": {"freq": 1, "positions": [4]},
                "http://example.com/3": {"freq": 3, "positions": [0, 5, 10]},
            },
            "wisdom": {
                "http://example.com/3": {"freq": 1, "positions": [1]},
            },
        }

    def test_calculate_tfidf_score_normal_case(self):
        score = calculate_tfidf_score(
            term_freq=5, doc_freq=2, total_docs=10, doc_length=100
        )
        self.assertGreater(score, 0)
        self.assertIsInstance(score, float)

    def test_calculate_tfidf_score_zero_term_freq(self):
        score = calculate_tfidf_score(
            term_freq=0, doc_freq=2, total_docs=10, doc_length=100
        )
        self.assertEqual(score, 0.0)

    def test_calculate_tfidf_score_zero_doc_freq(self):
        score = calculate_tfidf_score(
            term_freq=5, doc_freq=0, total_docs=10, doc_length=100
        )
        self.assertEqual(score, 0.0)

    def test_calculate_document_length(self):
        length = calculate_document_length(self.index, "http://example.com/1")
        self.assertEqual(length, 3)

    def test_rank_pages_single_word(self):
        results = rank_pages(self.index, ["good"])
        self.assertIsInstance(results, list)
        self.assertGreater(len(results), 0)
        urls = [url for url, score in results]
        self.assertIn("http://example.com/1", urls)
        self.assertIn("http://example.com/2", urls)

    def test_rank_pages_multiple_words(self):
        results = rank_pages(self.index, ["good", "life"])
        self.assertIsInstance(results, list)
        if results:
            url, score = results[0]
            self.assertIsInstance(url, str)
            self.assertIsInstance(score, float)

    def test_rank_pages_missing_word(self):
        results = rank_pages(self.index, ["nonexistent"])
        self.assertEqual(results, [])

    def test_rank_pages_empty_query(self):
        results = rank_pages(self.index, [])
        self.assertEqual(results, [])

    def test_find_phrase_single_word(self):
        results = find_phrase(self.index, "good")
        self.assertIn("http://example.com/1", results)
        self.assertIn("http://example.com/2", results)

    def test_find_phrase_two_words_consecutive(self):
        index_with_phrase = {
            "good": {
                "http://example.com/1": {"freq": 1, "positions": [0]},
            },
            "life": {
                "http://example.com/1": {"freq": 1, "positions": [1]},
            },
        }
        results = find_phrase(index_with_phrase, "good life")
        self.assertIn("http://example.com/1", results)

    def test_find_phrase_two_words_not_consecutive(self):
        results = find_phrase(self.index, "good wisdom")
        self.assertEqual(results, [])

    def test_find_phrase_missing_word(self):
        results = find_phrase(self.index, "good missing")
        self.assertEqual(results, [])

    def test_find_phrase_empty(self):
        results = find_phrase(self.index, "")
        self.assertEqual(results, [])

    def test_levenshtein_distance_identical(self):
        distance = levenshtein_distance("hello", "hello")
        self.assertEqual(distance, 0)

    def test_levenshtein_distance_one_substitution(self):
        distance = levenshtein_distance("hello", "hallo")
        self.assertEqual(distance, 1)

    def test_levenshtein_distance_one_insertion(self):
        distance = levenshtein_distance("hello", "helloo")
        self.assertEqual(distance, 1)

    def test_levenshtein_distance_one_deletion(self):
        distance = levenshtein_distance("hello", "helo")
        self.assertEqual(distance, 1)

    def test_levenshtein_distance_empty_strings(self):
        distance = levenshtein_distance("", "hello")
        self.assertEqual(distance, 5)

    def test_suggest_corrections_exact_match(self):
        suggestions = suggest_corrections(self.index, "good")
        self.assertEqual(suggestions, [])

    def test_suggest_corrections_close_match(self):
        suggestions = suggest_corrections(self.index, "goood")
        self.assertIn("good", suggestions)

    def test_suggest_corrections_no_close_match(self):
        suggestions = suggest_corrections(self.index, "xyz")
        self.assertEqual(len(suggestions), 0)

    def test_suggest_corrections_max_suggestions(self):
        large_index = {f"word{i}": {} for i in range(100)}
        large_index["test"] = {}
        suggestions = suggest_corrections(large_index, "tast", max_suggestions=3)
        self.assertLessEqual(len(suggestions), 3)


if __name__ == "__main__":
    unittest.main()
