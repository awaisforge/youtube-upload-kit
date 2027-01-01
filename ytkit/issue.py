"""One problem found in a video's metadata."""

from dataclasses import dataclass

ERROR = "error"  # YouTube rejects or ignores it
WARNING = "warning"  # the upload works, but something is probably wrong


@dataclass(frozen=True)
class Issue:
    level: str
    field: str
    message: str
