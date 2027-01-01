import unittest

from .srt import Cue, check_cues, format_srt, format_text, format_vtt, parse_srt, shift_cues

SAMPLE = "1\n00:00:00,000 --> 00:00:02,000\nHello\nthere\n\n2\n00:00:02,500 --> 01:00:04,000\nBye\n"
CUES = [Cue(0, 2000, "Hello\nthere"), Cue(2500, 3_604_000, "Bye")]


class SrtTest(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(parse_srt(SAMPLE), CUES)
        self.assertEqual(parse_srt(SAMPLE.replace("\n", "\r\n")), CUES)

    def test_round_trip(self):
        self.assertEqual(format_srt(CUES), SAMPLE)

    def test_bad_timing(self):
        for text in ("", "1\nHello", "1\n00:00 --> 00:01\nHello"):
            with self.subTest(text), self.assertRaises(ValueError):
                parse_srt(text)

    def test_check(self):
        self.assertEqual(check_cues(CUES), [])
        cases = {
            "ends before": [Cue(2000, 1000, "Hi")],
            "too fast": [Cue(0, 500, "Far too many words")],
            "previous one": [Cue(0, 2000, "Hi"), Cue(1000, 3000, "Hi")],
            "no text": [Cue(0, 1000, "")],
            "3 lines": [Cue(0, 1000, "a\nb\nc")],
            "longer than": [Cue(0, 9000, "a" * 43)],
        }
        for expected, cues in cases.items():
            with self.subTest(expected):
                issues = check_cues(cues)
                self.assertEqual(len(issues), 1)
                self.assertIn(expected, issues[0].message)

    def test_shift(self):
        cues = [Cue(0, 1000, "a"), Cue(1000, 3000, "b")]
        self.assertEqual(shift_cues(cues, 500), [Cue(500, 1500, "a"), Cue(1500, 3500, "b")])
        self.assertEqual(shift_cues(cues, -2000), [Cue(0, 1000, "b")])

    def test_vtt(self):
        expected = "WEBVTT\n\n00:00:00.000 --> 00:00:01.000\na\n\n00:00:01.000 --> 00:00:02.000\nb\n"
        self.assertEqual(format_vtt([Cue(0, 1000, "a"), Cue(1000, 2000, "b")]), expected)

    def test_text(self):
        cues = [Cue(0, 1, "<i>Hello</i>\nthere"), Cue(1, 2, ""), Cue(2, 3, "if 2 < 3")]
        self.assertEqual(format_text(cues), "Hello there if 2 < 3")
