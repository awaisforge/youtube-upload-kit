"""Loads a video's metadata from a file and runs every check on it."""

import json
from dataclasses import dataclass, field
from pathlib import Path

from .chapters import check_chapters
from .description import check_description
from .hashtags import check_hashtags
from .issue import Issue
from .tags import check_tags
from .thumbnail import check_thumbnail
from .title import check_title


@dataclass
class Metadata:
    title: str
    description: str = ""
    tags: list[str] = field(default_factory=list)
    thumbnail: Path | None = None


def split_tags(text: str) -> list[str]:
    return [tag for part in text.splitlines() for tag in map(str.strip, part.split(",")) if tag]


def load_json(path: Path) -> Metadata:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or not isinstance(data.get("title"), str):
        raise ValueError(f"{path} has no title")
    tags = data.get("tags") or []
    return Metadata(
        title=data["title"],
        description=data.get("description") or "",
        tags=split_tags(tags) if isinstance(tags, str) else [str(tag).strip() for tag in tags],
        thumbnail=path.parent / data["thumbnail"] if data.get("thumbnail") else None,
    )


def check_metadata(video: Metadata) -> list[Issue]:
    issues = check_title(video.title) + check_description(video.description) + check_tags(video.tags)
    issues += check_hashtags(video.title, video.description) + check_chapters(video.description)
    return issues + (check_thumbnail(video.thumbnail) if video.thumbnail else [])
