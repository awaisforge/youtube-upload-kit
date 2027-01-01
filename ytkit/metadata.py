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


def load_markdown(path: Path) -> Metadata:
    """Reads sections named Title, Description, Tags and Thumbnail. Other headings stay part of the text."""
    sections: dict[str, list[str]] = {}
    current: list[str] = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        name = line.lstrip("#").strip().rstrip(":").lower()
        if line.startswith("#") and name in ("title", "description", "tags", "thumbnail"):
            current = sections.setdefault(name, [])
        elif not line.startswith("```"):
            current.append(line)
    text = {name: "\n".join(lines).strip() for name, lines in sections.items()}
    if "title" not in text:
        raise ValueError(f"{path} has no Title heading")
    return Metadata(
        title=text["title"],
        description=text.get("description", ""),
        tags=split_tags(text.get("tags", "")),
        thumbnail=path.parent / text["thumbnail"] if text.get("thumbnail") else None,
    )


def load(path: Path) -> Metadata:
    return load_markdown(path) if path.suffix.lower() == ".md" else load_json(path)


def find_files(paths: list[Path]) -> list[Path]:
    """Expands folders to the metadata files in them, and skips other JSON and Markdown files there."""
    found = []
    for path in paths:
        if not path.is_dir():
            found.append(path)
            continue
        for candidate in sorted(path.rglob("*")):
            if candidate.suffix.lower() in (".json", ".md"):
                try:
                    load(candidate)
                except ValueError:
                    continue
                found.append(candidate)
    if not found:
        raise ValueError("no metadata files found")
    return found


def check_metadata(video: Metadata) -> list[Issue]:
    issues = check_title(video.title) + check_description(video.description) + check_tags(video.tags)
    issues += check_hashtags(video.title, video.description) + check_chapters(video.description)
    return issues + (check_thumbnail(video.thumbnail) if video.thumbnail else [])
