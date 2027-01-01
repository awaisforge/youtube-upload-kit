import json
import tempfile
import unittest
from pathlib import Path

from .metadata import check_metadata, load, load_json


class MetadataTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def write(self, name, text):
        path = self.folder / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_json(self):
        data = {"title": "A", "description": "B", "tags": "x, y z", "thumbnail": "t.png"}
        video = load_json(self.write("v.json", json.dumps(data)))
        self.assertEqual((video.title, video.description, video.tags), ("A", "B", ["x", "y z"]))
        self.assertEqual(video.thumbnail, self.folder / "t.png")

    def test_json_without_title(self):
        for text in ("{}", "[]", '{"title": 5}'):
            with self.subTest(text), self.assertRaises(ValueError):
                load_json(self.write("v.json", text))

    def test_runs_every_check(self):
        data = {"title": "", "description": "#a " * 61 + "\n0:05 x", "tags": ["a", "A"], "thumbnail": "no.png"}
        fields = {issue.field for issue in check_metadata(load_json(self.write("v.json", json.dumps(data))))}
        self.assertEqual(fields, {"title", "tags", "hashtags", "chapters", "thumbnail"})

    def test_markdown(self):
        text = "# Notes\nignored\n## Title\nMy video\n## Description:\n```\nHello\n# Not a section\n```\n## Tags\na, b c\nd\n"
        video = load(self.write("v.md", text))
        self.assertEqual((video.title, video.description), ("My video", "Hello\n# Not a section"))
        self.assertEqual(video.tags, ["a", "b c", "d"])
        self.assertIsNone(video.thumbnail)

    def test_markdown_without_title(self):
        with self.assertRaises(ValueError):
            load(self.write("v.md", "# Readme"))
