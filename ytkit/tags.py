"""Checks for video tags."""

from .issue import ERROR, WARNING, Issue

MAX_TAGS = 500


def tags_length(tags: list[str]) -> int:
    """Length as YouTube counts it: separators count, and a tag with a space counts as if it were in quotes."""
    return sum(len(tag) + (2 if " " in tag else 0) for tag in tags) + max(len(tags) - 1, 0)


def check_tags(tags: list[str]) -> list[Issue]:
    issues = []
    length = tags_length(tags)
    if length > MAX_TAGS:
        issues.append(Issue(ERROR, "tags", f"The tags need {length} characters. The limit is {MAX_TAGS}."))
    seen = set()
    for tag in tags:
        key = tag.casefold()
        if key in seen:
            issues.append(Issue(WARNING, "tags", f'The tag "{tag}" is listed twice.'))
        seen.add(key)
    return issues


def fit_tags(tags: list[str]) -> list[str]:
    """Keeps tags in order, without repeats, and leaves out the ones that would go over the limit."""
    kept: list[str] = []
    seen = set()
    for tag in tags:
        if tag.casefold() not in seen and tags_length([*kept, tag]) <= MAX_TAGS:
            kept.append(tag)
            seen.add(tag.casefold())
    return kept
