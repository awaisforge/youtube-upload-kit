import unittest

from .tags import check_tags, tags_length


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
