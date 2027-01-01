"""Reads, checks and converts SRT subtitles."""

import re
from dataclasses import dataclass

from .issue import ERROR, WARNING, Issue

MAX_LINES = 2
MAX_LINE = 42  # characters
MAX_SPEED = 20  # characters per second

TIMING = re.compile(r"(\d+):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d+):(\d{2}):(\d{2})[,.](\d{3}).*")


@dataclass(frozen=True)
class Cue:
    start: int  # milliseconds
    end: int
    text: str


def to_ms(hours: str, minutes: str, seconds: str, ms: str) -> int:
    return ((int(hours) * 60 + int(minutes)) * 60 + int(seconds)) * 1000 + int(ms)


def parse_srt(text: str) -> list[Cue]:
    cues = []
    for block in re.split(r"\n\s*\n", text.replace("\r\n", "\n").strip()):
        lines = block.strip().splitlines()
        if lines and lines[0].strip().isdigit():
            lines = lines[1:]
        match = TIMING.fullmatch(lines[0].strip()) if lines else None
        if not match:
            raise ValueError(f"subtitle {len(cues) + 1} has no valid timing line")
        parts = match.groups()
        cues.append(Cue(to_ms(*parts[:4]), to_ms(*parts[4:]), "\n".join(line.strip() for line in lines[1:])))
    return cues


def format_ms(ms: int, separator: str = ",") -> str:
    seconds, ms = divmod(ms, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02}{separator}{ms:03}"


def format_srt(cues: list[Cue]) -> str:
    """Writes the cues with new numbers from 1."""
    blocks = (f"{n}\n{format_ms(c.start)} --> {format_ms(c.end)}\n{c.text}\n" for n, c in enumerate(cues, 1))
    return "\n".join(blocks)


def check_cues(cues: list[Cue]) -> list[Issue]:
    issues = []
    previous_end = 0
    for number, cue in enumerate(cues, 1):
        name = f"subtitle {number}"
        if cue.end <= cue.start:
            issues.append(Issue(ERROR, name, "It ends before it starts."))
        elif len(cue.text) * 1000 / (cue.end - cue.start) > MAX_SPEED:
            issues.append(Issue(WARNING, name, f"It is too fast to read (more than {MAX_SPEED} characters per second)."))
        if cue.start < previous_end:
            issues.append(Issue(WARNING, name, "It starts before the previous one ends."))
        lines = cue.text.splitlines()
        if not lines:
            issues.append(Issue(WARNING, name, "It has no text."))
        if len(lines) > MAX_LINES:
            issues.append(Issue(WARNING, name, f"It has {len(lines)} lines. Use {MAX_LINES} at most."))
        if any(len(line) > MAX_LINE for line in lines):
            issues.append(Issue(WARNING, name, f"A line is longer than {MAX_LINE} characters."))
        previous_end = max(previous_end, cue.end)
    return issues


def shift_cues(cues: list[Cue], ms: int) -> list[Cue]:
    """Moves every cue. Cues that would end before the video starts are left out."""
    return [Cue(max(c.start + ms, 0), c.end + ms, c.text) for c in cues if c.end + ms > 0]


def format_vtt(cues: list[Cue]) -> str:
    blocks = (f"{format_ms(c.start, '.')} --> {format_ms(c.end, '.')}\n{c.text}\n" for c in cues)
    return "\n".join(["WEBVTT\n", *blocks])


def format_text(cues: list[Cue]) -> str:
    """Returns the spoken words as one paragraph, without tags such as <i>."""
    return " ".join(re.sub(r"</?[a-zA-Z][^>]*>", "", " ".join(c.text for c in cues)).split())
