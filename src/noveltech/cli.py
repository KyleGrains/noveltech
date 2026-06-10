from __future__ import annotations

import argparse
from pathlib import Path
import sys

from .ingest import extract_concepts, extract_story_seed, read_text
from .mixer import mix_books
from .render import render_markdown


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "mix":
        return run_mix(args)

    parser.print_help()
    return 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="noveltech",
        description="Mix technical learning into novel-style reading sessions.",
    )
    subcommands = parser.add_subparsers(dest="command")

    mix = subcommands.add_parser("mix", help="generate a mixed reading session")
    mix.add_argument("--technical", required=True, type=Path, help="technical text file")
    mix.add_argument("--novel", required=True, type=Path, help="story premise or excerpt")
    mix.add_argument("--out", type=Path, help="output Markdown path")
    mix.add_argument("--chapters", type=int, default=5, help="number of chapters")
    mix.add_argument("--concepts", type=int, default=8, help="max concepts to extract")
    return parser


def run_mix(args: argparse.Namespace) -> int:
    technical_text = read_text(args.technical)
    novel_text = read_text(args.novel)

    concepts = extract_concepts(technical_text, limit=args.concepts)
    seed = extract_story_seed(novel_text)
    book = mix_books(concepts, seed, chapter_count=args.chapters)
    markdown = render_markdown(book)

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(markdown, encoding="utf-8")
        print(f"Wrote {args.out}")
    else:
        sys.stdout.write(markdown)
    return 0
