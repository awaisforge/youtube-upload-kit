import unittest

from .tags import check_tags, fit_tags, tags_length


class TagsTest(unittest.TestCase):
    def test_length_counts_separators_and_quotes(self):
        self.assertEqual(tags_length([]), 0)
        self.assertEqual(tags_length(["cats", "dogs"]), 9)
        self.assertEqual(tags_length(["funny cats", "dogs"]), 17)

    def test_limit(self):
        self.assertEqual(check_tags(["a" * 500]), [])
        self.assertEqual([i.level for i in check_tags(["a" * 250, "b" * 250])], ["error"])

    def test_duplicates_ignore_case(self):
        self.assertEqual([i.level for i in check_tags(["Cats", "cats"])], ["warning"])

    def test_fit_skips_repeats_and_tags_that_are_too_long(self):
        self.assertEqual(fit_tags(["a" * 490, "A" * 490, "b" * 20, "c"]), ["a" * 490, "c"])
