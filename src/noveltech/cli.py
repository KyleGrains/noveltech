from __future__ import annotations

import argparse
from pathlib import Path
import sys

from .ingest import extract_concepts, extract_story_seed, read_source_text
from .mixer import mix_books
from .presets import PUBLIC_NOVELS, choose_public_novel, get_public_novel, public_novel_choices
from .render import render_markdown


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if hasattr(args, "handler"):
        return args.handler(args)

    parser.print_help()
    return 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="noveltech",
        description="Mix technical learning into novel-style reading sessions.",
    )
    subcommands = parser.add_subparsers(dest="command")

    list_public = subcommands.add_parser(
        "public-novels",
        help="list built-in public-domain story presets",
    )
    list_public.set_defaults(handler=run_public_novels)

    mix = subcommands.add_parser("mix", help="generate a mixed reading session")
    mix.add_argument("--technical", required=True, type=Path, help="technical text or PDF file")
    mix.add_argument("--novel", type=Path, help="story premise or excerpt")
    mix.add_argument(
        "--public-novel",
        choices=sorted(PUBLIC_NOVELS),
        help="use a built-in public-domain story preset",
    )
    mix.add_argument(
        "--choose-public-novel",
        action="store_true",
        help="choose a built-in public-domain story preset interactively",
    )
    mix.add_argument("--out", type=Path, help="output Markdown path")
    mix.add_argument("--chapters", type=int, default=5, help="number of chapters")
    mix.add_argument("--concepts", type=int, default=8, help="max concepts to extract")
    mix.set_defaults(handler=run_mix)
    return parser


def run_mix(args: argparse.Namespace) -> int:
    story_sources = [
        bool(args.novel),
        bool(args.public_novel),
        bool(args.choose_public_novel),
    ]
    if sum(story_sources) != 1:
        raise SystemExit(
            "Choose exactly one story source: --novel, --public-novel, or --choose-public-novel"
        )

    technical_text = read_source_text(args.technical)

    if args.public_novel:
        seed = get_public_novel(args.public_novel)
    elif args.choose_public_novel:
        seed = choose_public_novel()
    else:
        novel_text = read_source_text(args.novel)
        seed = extract_story_seed(novel_text)

    concepts = extract_concepts(technical_text, limit=args.concepts)
    book = mix_books(concepts, seed, chapter_count=args.chapters)
    markdown = render_markdown(book)

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(markdown, encoding="utf-8")
        print(f"Wrote {args.out}")
    else:
        sys.stdout.write(markdown)
    return 0


def run_public_novels(_: argparse.Namespace) -> int:
    for key, seed in public_novel_choices():
        print(f"{key:20} {seed.title}")
    return 0
