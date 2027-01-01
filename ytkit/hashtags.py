"""Finds hashtags in the title and description."""

import re

from .issue import ERROR, Issue

MAX_HASHTAGS = 60

# \w does not match the vowel signs of Hindi and other Indic scripts, so list what ends a hashtag instead.
# The lookbehind skips links such as example.com/page#part.
HASHTAG = re.compile(r"""(?<![^\s(\[])#([^\s#.,!?:;()\[\]"'<>/]+)""")


def find_hashtags(text: str) -> list[str]:
    return HASHTAG.findall(text)


def check_hashtags(title: str, description: str) -> list[Issue]:
    count = len(find_hashtags(title)) + len(find_hashtags(description))
    if count > MAX_HASHTAGS:
        return [Issue(ERROR, "hashtags", f"There are {count} hashtags. YouTube ignores all of them above {MAX_HASHTAGS}.")]
    return []
