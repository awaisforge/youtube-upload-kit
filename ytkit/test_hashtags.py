import unittest

from .hashtags import check_hashtags, find_hashtags


class HashtagsTest(unittest.TestCase):
    def test_finds_hashtags(self):
        self.assertEqual(find_hashtags("New video! #shorts, (#science)."), ["shorts", "science"])

    def test_keeps_hindi_vowel_signs(self):
        self.assertEqual(find_hashtags("#\u0939\u093f\u0902\u0926\u0940 video"), ["\u0939\u093f\u0902\u0926\u0940"])

    def test_skips_links(self):
        self.assertEqual(find_hashtags("https://example.com/page#part"), [])

    def test_limit_covers_title_and_description(self):
        self.assertEqual(check_hashtags("#a", "#b " * 59), [])
        self.assertEqual(len(check_hashtags("#a", "#b " * 60)), 1)
