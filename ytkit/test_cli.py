import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from .cli import main


class CliTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def write(self, name, text):
        path = self.folder / name
        path.write_text(text, encoding="utf-8")
        return str(path)

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(list(args))
        return code, out.getvalue(), err.getvalue()

    def test_check_exit_codes(self):
        good = self.write("good.json", json.dumps({"title": "A", "description": "B"}))
        bad = self.write("bad.json", json.dumps({"title": "a" * 101, "description": "B"}))
        self.assertEqual(self.run_cli("check", good), (0, f"{good}: OK\n", ""))
        code, out, _ = self.run_cli("check", good, bad)
        self.assertEqual(code, 1)
        self.assertIn("error: title: The title has 101 characters", out)

    def test_unreadable_file(self):
        for path in (str(self.folder / "missing.json"), self.write("broken.json", "{")):
            code, _, err = self.run_cli("check", path)
            self.assertEqual(code, 2)
            self.assertTrue(err.startswith("ytkit: "))

    def test_json_output(self):
        path = self.write("v.json", json.dumps({"title": "", "description": "B"}))
        code, out, _ = self.run_cli("check", "--json", path)
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)[path], [{"level": "error", "field": "title", "message": "The title is empty."}])

    def test_check_folder(self):
        self.write("a.json", json.dumps({"title": "A", "description": "B"}))
        self.write("b.md", "# Title\nB\n# Description\nC")
        self.write("README.md", "# Something else")
        self.write("package.json", '{"name": "x"}')
        code, out, _ = self.run_cli("check", str(self.folder))
        self.assertEqual(code, 0)
        self.assertEqual(out.count(": OK"), 2)

    def test_check_folder_without_metadata(self):
        self.assertEqual(self.run_cli("check", str(self.folder))[0], 2)

    def test_tags(self):
        path = self.write("v.json", json.dumps({"title": "A", "tags": ["cats", "Cats", "funny cats"]}))
        code, out, err = self.run_cli("tags", path)
        self.assertEqual((code, out), (0, "cats, funny cats\n"))
        self.assertIn("Kept 2 of 3 tags, 17 characters", err)

    def test_srt_check(self):
        good = self.write("good.srt", "1\n00:00:00,000 --> 00:00:02,000\nHello\n")
        bad = self.write("bad.srt", "1\n00:00:02,000 --> 00:00:01,000\nHello\n")
        self.assertEqual(self.run_cli("srt", "check", good)[0], 0)
        self.assertEqual(self.run_cli("srt", "check", bad)[0], 1)

    def test_srt_shift(self):
        path = self.write("v.srt", "1\n00:00:02,000 --> 00:00:03,000\nHello\n")
        self.assertIn("00:00:03,500 --> 00:00:04,500", self.run_cli("srt", "shift", path, "1.5")[1])
        self.assertIn("00:00:01,000 --> 00:00:02,000", self.run_cli("srt", "shift", path, "-1")[1])

    def test_srt_conversions(self):
        path = self.write("v.srt", "1\n00:00:02,000 --> 00:00:03,000\nHello\n")
        self.assertTrue(self.run_cli("srt", "vtt", path)[1].startswith("WEBVTT\n\n00:00:02.000"))
        self.assertEqual(self.run_cli("srt", "text", path)[1], "Hello\n")

    def test_chapters(self):
        path = self.write("clips.csv", 'Intro,0:15\n"Cats, dogs",2:00\nEnd,0:30\n')
        self.assertEqual(self.run_cli("chapters", path)[1], "00:00 Intro\n00:15 Cats, dogs\n02:15 End\n")
        self.assertEqual(self.run_cli("chapters", self.write("bad.csv", "Intro\n"))[0], 2)
