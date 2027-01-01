import unittest

from .description import check_description


def levels(text):
    return [issue.level for issue in check_description(text)]


class DescriptionTest(unittest.TestCase):
    def test_limit_in_characters(self):
        self.assertEqual(levels("a" * 5000), [])
        self.assertEqual(levels("a" * 5001), ["error"])

    def test_limit_in_bytes_is_a_warning(self):
        self.assertEqual(levels("\u0939" * 1666), [])
        self.assertEqual(levels("\u0939" * 1667), ["warning"])

    def test_empty(self):
        self.assertEqual(levels(""), ["warning"])

    def test_angle_brackets(self):
        self.assertEqual(levels("see -> here"), ["error"])
