"""Checks for the video description."""

from .issue import ERROR, WARNING, Issue

MAX_DESCRIPTION = 5000


def check_description(text: str) -> list[Issue]:
    issues = []
    size = len(text.encode("utf-8"))
    if len(text) > MAX_DESCRIPTION:
        issues.append(
            Issue(ERROR, "description", f"The description has {len(text)} characters. The limit is {MAX_DESCRIPTION}.")
        )
    elif size > MAX_DESCRIPTION:
        # Some upload tools count bytes. Hindi, Urdu and emoji need 2 to 4 bytes per character.
        issues.append(
            Issue(WARNING, "description", f"The description is {size} bytes. Tools that count bytes may reject it.")
        )
    if "<" in text or ">" in text:
        issues.append(Issue(ERROR, "description", "The description contains < or >, which YouTube does not allow."))
    if not text.strip():
        issues.append(Issue(WARNING, "description", "The description is empty."))
    return issues
