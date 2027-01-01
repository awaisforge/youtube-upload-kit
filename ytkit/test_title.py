import unittest

from .title import check_title


def levels(title):
    return [issue.level for issue in check_title(title)]


class TitleTest(unittest.TestCase):
    def test_good_title(self):
        self.assertEqual(levels("How a microphone works"), [])

    def test_empty_title(self):
        self.assertEqual(levels("   "), ["error"])

    def test_length_limits(self):
        self.assertEqual(levels("a" * 70), [])
        self.assertEqual(levels("a" * 71), ["warning"])
        self.assertEqual(levels("a" * 100), ["warning"])
        self.assertEqual(levels("a" * 101), ["error"])

    def test_angle_brackets(self):
        self.assertEqual(levels("Top 5 <new>"), ["error"])
