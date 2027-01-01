import unittest

from .srt import Cue, format_srt, parse_srt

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
