import unittest

from .timecode import format_time, parse_time


class TimecodeTest(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(parse_time("0:00"), 0)
        self.assertEqual(parse_time("01:02"), 62)
        self.assertEqual(parse_time("1:02:03"), 3723)

    def test_rejects_bad_times(self):
        for text in ("", "12", "1:2", "0:60", "1:60:00", "abc"):
            with self.subTest(text), self.assertRaises(ValueError):
                parse_time(text)

    def test_format_round_trip(self):
        for seconds in (0, 59, 60, 3599, 3600, 36_061):
            self.assertEqual(parse_time(format_time(seconds)), seconds)
