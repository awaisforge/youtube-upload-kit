import tempfile
import unittest
from pathlib import Path

from .thumbnail import check_thumbnail, image_size


def png(width, height):
    return b"\x89PNG\r\n\x1a\n" + b"\0\0\0\rIHDR" + width.to_bytes(4, "big") + height.to_bytes(4, "big")


def jpeg(width, height):
    app0 = b"\xff\xe0\x00\x04ab"
    frame = b"\xff\xc0\x00\x11\x08" + height.to_bytes(2, "big") + width.to_bytes(2, "big")
    return b"\xff\xd8" + app0 + frame + b"\0" * 10


class ThumbnailTest(unittest.TestCase):
    def levels(self, data):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "thumb")
            path.write_bytes(data)
            return [issue.level for issue in check_thumbnail(path)]

    def test_reads_sizes(self):
        self.assertEqual(image_size(png(1280, 720)), (1280, 720))
        self.assertEqual(image_size(jpeg(1920, 1080)), (1920, 1080))
        self.assertIsNone(image_size(b"GIF89a"))
        self.assertIsNone(image_size(b"\xff\xd8\xff"))

    def test_good_shapes(self):
        self.assertEqual(self.levels(png(1280, 720)), [])
        self.assertEqual(self.levels(jpeg(1080, 1920)), [])

    def test_bad_thumbnails(self):
        self.assertEqual(self.levels(png(1000, 1000)), ["warning"])
        self.assertEqual(self.levels(png(320, 180)), ["error"])
        self.assertEqual(self.levels(b"text"), ["error"])

    def test_missing_file(self):
        self.assertEqual([i.level for i in check_thumbnail(Path("missing.png"))], ["error"])
