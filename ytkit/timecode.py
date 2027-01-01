"""Converts between seconds and the timestamps used in descriptions."""

import re

TIME = re.compile(r"(?:(\d+):)?(\d{1,2}):(\d{2})")


def parse_time(text: str) -> int:
    """Turns 1:02 or 1:02:03 into seconds."""
    match = TIME.fullmatch(text.strip())
    if not match:
        raise ValueError(f"{text!r} is not a timestamp such as 1:02 or 1:02:03")
    hours, minutes, seconds = (int(part or 0) for part in match.groups())
    if seconds > 59 or minutes > 59:
        raise ValueError(f"{text!r} has more than 59 minutes or seconds")
    return hours * 3600 + minutes * 60 + seconds


def format_time(seconds: int) -> str:
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours}:{minutes:02}:{seconds:02}" if hours else f"{minutes:02}:{seconds:02}"
