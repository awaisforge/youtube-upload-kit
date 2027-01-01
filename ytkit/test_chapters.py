import unittest

from .chapters import Chapter, build_chapters, check_chapters, format_chapters, parse_chapters


class ChaptersTest(unittest.TestCase):
    def test_parse_common_styles(self):
        text = "Intro text\n00:00 Start\n- 1:05 - Middle\n(1:00:00) End\nSee 2:30 for more"
        self.assertEqual(parse_chapters(text), [Chapter(0, "Start"), Chapter(65, "Middle"), Chapter(3600, "End")])

    def test_good_chapters(self):
        self.assertEqual(check_chapters("00:00 A\n00:10 B\n00:20 C"), [])

    def test_no_chapters_is_fine(self):
        self.assertEqual(check_chapters("Just a description"), [])

    def test_each_rule(self):
        cases = {
            "00:05 A\n00:20 B\n00:40 C": "00:00",
            "00:00 A\n00:20 B": "at least 3",
            "00:00 A\n00:09 B\n00:40 C": "9 s long",
            "00:00 A\n00:40 B\n00:20 C": "not later",
            "00:00 A\n00:20\n00:40 C": "no title",
        }
        for text, expected in cases.items():
            with self.subTest(expected):
                messages = [issue.message for issue in check_chapters(text)]
                self.assertEqual(len(messages), 1)
                self.assertIn(expected, messages[0])

    def test_build(self):
        text = format_chapters(build_chapters([("Intro", 15), ("Part 1", 3600), ("End", 30)]))
        self.assertEqual(text, "00:00 Intro\n00:15 Part 1\n1:00:15 End")
        self.assertEqual(check_chapters(text), [])
