"""Checks a thumbnail without needing an image library."""

from pathlib import Path

from .issue import ERROR, WARNING, Issue

MAX_BYTES = 50 * 1024 * 1024
MIN_SIDE = 640  # width for videos, height for Shorts


def image_size(data: bytes) -> tuple[int, int] | None:
    """Returns (width, height) of a PNG or JPEG, or None for anything else."""
    if data.startswith(b"\x89PNG\r\n\x1a\n") and len(data) >= 24:
        return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
    if not data.startswith(b"\xff\xd8"):
        return None
    position = 2
    while position + 9 <= len(data) and data[position] == 0xFF:
        marker = data[position + 1]
        if marker == 0xFF:  # padding
            position += 1
            continue
        # The start-of-frame markers hold the size. C4, C8 and CC share the range but mean something else.
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height = int.from_bytes(data[position + 5 : position + 7], "big")
            width = int.from_bytes(data[position + 7 : position + 9], "big")
            return width, height
        position += 2 + int.from_bytes(data[position + 2 : position + 4], "big")
    return None


def check_thumbnail(path: Path) -> list[Issue]:
    if not path.is_file():
        return [Issue(ERROR, "thumbnail", f"{path} does not exist.")]
    data = path.read_bytes()
    size = image_size(data)
    if size is None:
        return [Issue(ERROR, "thumbnail", f"{path.name} is not a readable PNG or JPEG.")]
    issues = []
    if len(data) > MAX_BYTES:
        issues.append(Issue(ERROR, "thumbnail", f"{path.name} is larger than 50 MB."))
    width, height = size
    if max(width, height) < MIN_SIDE:
        issues.append(Issue(ERROR, "thumbnail", f"{path.name} is {width}x{height}. The long side needs {MIN_SIDE} pixels."))
    ratio = max(width, height) / max(min(width, height), 1)
    if abs(ratio - 16 / 9) > 0.02:
        issues.append(Issue(WARNING, "thumbnail", f"{path.name} is {width}x{height}, which is not 16:9 or 9:16."))
    return issues
