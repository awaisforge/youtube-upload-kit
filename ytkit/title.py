"""Checks for the video title."""

from .issue import ERROR, WARNING, Issue

MAX_TITLE = 100
LONG_TITLE = 70


def check_title(title: str) -> list[Issue]:
    title = title.strip()
    if not title:
        return [Issue(ERROR, "title", "The title is empty.")]
    issues = []
    if len(title) > MAX_TITLE:
        issues.append(Issue(ERROR, "title", f"The title has {len(title)} characters. The limit is {MAX_TITLE}."))
    elif len(title) > LONG_TITLE:
        issues.append(Issue(WARNING, "title", f"The title has {len(title)} characters, so small screens may cut it off."))
    if "<" in title or ">" in title:
        issues.append(Issue(ERROR, "title", "The title contains < or >, which YouTube does not allow."))
    return issues
