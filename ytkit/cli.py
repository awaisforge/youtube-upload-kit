"""Command line interface."""

import argparse
import csv
import json
import sys
from dataclasses import asdict
from pathlib import Path

from .chapters import build_chapters, format_chapters
from .issue import ERROR, Issue
from .metadata import check_metadata, find_files, load
from .srt import check_cues, format_srt, format_text, format_vtt, parse_srt, shift_cues
from .tags import fit_tags, tags_length
from .timecode import parse_time


def show(name: str, issues: list[Issue]) -> None:
    print(f"{name}: {'OK' if not issues else ''}".rstrip())
    for issue in issues:
        print(f"  {issue.level}: {issue.field}: {issue.message}")


def has_errors(results: dict[str, list[Issue]]) -> bool:
    return any(issue.level == ERROR for issues in results.values() for issue in issues)


def run_check(args: argparse.Namespace) -> int:
    results = {str(path): check_metadata(load(path)) for path in find_files(args.files)}
    if args.json:
        print(json.dumps({name: [asdict(i) for i in issues] for name, issues in results.items()}, indent=2, ensure_ascii=False))
    else:
        for name, issues in results.items():
            show(name, issues)
    return 1 if has_errors(results) else 0


def run_tags(args: argparse.Namespace) -> int:
    tags = load(args.file).tags
    kept = fit_tags(tags)
    print(", ".join(kept))
    print(f"Kept {len(kept)} of {len(tags)} tags, {tags_length(kept)} characters.", file=sys.stderr)
    return 0


def run_srt(args: argparse.Namespace) -> int:
    cues = parse_srt(args.file.read_text(encoding="utf-8-sig"))
    if args.action == "shift":
        print(format_srt(shift_cues(cues, round(args.seconds * 1000))), end="")
        return 0
    if args.action == "vtt":
        print(format_vtt(cues), end="")
        return 0
    if args.action == "text":
        print(format_text(cues))
        return 0
    results = {str(args.file): check_cues(cues)}
    show(str(args.file), results[str(args.file)])
    return 1 if has_errors(results) else 0


def run_chapters(args: argparse.Namespace) -> int:
    with args.file.open(encoding="utf-8-sig", newline="") as file:
        rows = [row for row in csv.reader(file) if row]
    if any(len(row) != 2 for row in rows):
        raise ValueError(f"{args.file} needs two columns: title and length")
    print(format_chapters(build_chapters([(title.strip(), parse_time(length)) for title, length in rows])))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ytkit", description="Checks YouTube uploads.")
    commands = parser.add_subparsers(dest="command", required=True)

    check = commands.add_parser("check", help="check title, description, tags, chapters and thumbnail")
    check.add_argument("files", nargs="+", type=Path, help="JSON or Markdown files, or folders of them")
    check.add_argument("--json", action="store_true", help="print the result as JSON")
    check.set_defaults(run=run_check)

    tags = commands.add_parser("tags", help="print the tags that fit in the limit")
    tags.add_argument("file", type=Path)
    tags.set_defaults(run=run_tags)

    srt = commands.add_parser("srt", help="work with subtitles").add_subparsers(dest="action", required=True)
    for name, text in (
        ("check", "find subtitles that are hard to read"),
        ("shift", "move every subtitle in time"),
        ("vtt", "convert to WebVTT"),
        ("text", "print the words only"),
    ):
        action = srt.add_parser(name, help=text)
        action.add_argument("file", type=Path)
        if name == "shift":
            action.add_argument("seconds", type=float, help="for example 1.5, or -2 to show them earlier")
        action.set_defaults(run=run_srt)

    chapters = commands.add_parser("chapters", help="make chapters from a CSV of clip titles and lengths")
    chapters.add_argument("file", type=Path)
    chapters.set_defaults(run=run_chapters)
    return parser


def main(argv: list[str] | None = None) -> int:
    # The Windows console may default to an encoding without Hindi, Urdu or emoji.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = build_parser().parse_args(argv)
    try:
        return args.run(args)
    except (OSError, ValueError) as error:
        print(f"ytkit: {error}", file=sys.stderr)
        return 2
