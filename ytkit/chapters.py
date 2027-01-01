"""Reads chapters from a description and checks YouTube's rules for them."""

import re
from dataclasses import dataclass

from .issue import WARNING, Issue
from .timecode import format_time, parse_time

MIN_CHAPTERS = 3
MIN_SECONDS = 10

LINE = re.compile(r"[\s\-*\u2022(\[]*((?:\d+:)?\d{1,2}:\d{2})[)\]]?[\s\-\u2013\u2014:|.]*(.*)")


@dataclass(frozen=True)
class Chapter:
    start: int
    title: str


def parse_chapters(description: str) -> list[Chapter]:
    """Returns the lines that start with a timestamp."""
    chapters = []
    for line in description.splitlines():
        match = LINE.fullmatch(line)
        if not match:
            continue
        try:
            chapters.append(Chapter(parse_time(match[1]), match[2].strip()))
        except ValueError:
            continue
    return chapters


def check_chapters(description: str) -> list[Issue]:
    """Every problem is a warning: the upload works, but YouTube shows no chapters."""
    chapters = parse_chapters(description)
    if not chapters:
        return []
    messages = []
    if chapters[0].start != 0:
        messages.append("The first chapter must start at 00:00.")
    if len(chapters) < MIN_CHAPTERS:
        messages.append(f"There are {len(chapters)} timestamps. Chapters need at least {MIN_CHAPTERS}.")
    for chapter, following in zip(chapters, chapters[1:]):
        length = following.start - chapter.start
        if length <= 0:
            messages.append(f"{format_time(following.start)} comes after {format_time(chapter.start)}, but is not later.")
        elif length < MIN_SECONDS:
            messages.append(f"The chapter at {format_time(chapter.start)} is {length} s long. The minimum is {MIN_SECONDS} s.")
    messages += [f"The chapter at {format_time(c.start)} has no title." for c in chapters if not c.title]
    return [Issue(WARNING, "chapters", message) for message in messages]


def build_chapters(clips: list[tuple[str, int]]) -> list[Chapter]:
    """Makes chapters for clips that play one after another. Each clip is (title, length in seconds)."""
    chapters = []
    start = 0
    for title, length in clips:
        chapters.append(Chapter(start, title))
        start += length
    return chapters


def format_chapters(chapters: list[Chapter]) -> str:
    return "\n".join(f"{format_time(c.start)} {c.title}" for c in chapters)
