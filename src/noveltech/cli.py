from __future__ import annotations

import argparse
from pathlib import Path
import sys

from .html_render import render_reading_plan_html
from .ingest import extract_concepts, extract_story_seed, read_source_text
from .mixer import mix_books
from .presets import PUBLIC_NOVELS, choose_public_novel, get_public_novel, public_novel_choices
from .reader import (
    create_fusion_plan_from_sources,
    create_reading_plan_from_paths,
    fetch_public_novel,
    public_novel_path,
)
from .read_render import render_reading_plan_markdown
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

    fetch = subcommands.add_parser(
        "fetch-public-novel",
        help="download a public-domain novel text for dual reading",
    )
    fetch.add_argument(
        "--public-novel",
        required=True,
        choices=sorted(PUBLIC_NOVELS),
        help="public-domain preset to download",
    )
    fetch.add_argument(
        "--directory",
        type=Path,
        default=Path("sources/public"),
        help="download directory",
    )
    fetch.set_defaults(handler=run_fetch_public_novel)

    fuse = subcommands.add_parser(
        "fuse",
        help="fuse any two local files, directories, or URLs into paired reading sessions",
    )
    fuse.add_argument("--source-a", required=True, help="first source: text, PDF, HTML, directory, or URL")
    fuse.add_argument("--source-b", required=True, help="second source: text, PDF, HTML, directory, or URL")
    fuse.add_argument("--title-a", help="display title for the first source")
    fuse.add_argument("--title-b", help="display title for the second source")
    fuse.add_argument("--label-a", default="Source A", help="track label for the first source")
    fuse.add_argument("--label-b", default="Source B", help="track label for the second source")
    fuse.add_argument("--sessions", type=int, default=8, help="number of paired sessions")
    fuse.add_argument("--words-a", type=int, default=650, help="max words per first-source passage")
    fuse.add_argument("--words-b", type=int, default=420, help="max words per second-source passage")
    fuse.add_argument("--format", choices=("markdown", "html"), help="output format; defaults from --out suffix")
    fuse.add_argument("--out", type=Path, help="output path")
    fuse.set_defaults(handler=run_fuse)

    read = subcommands.add_parser(
        "read",
        help="create a dual-reading plan with real novel and technical passages",
    )
    read.add_argument("--technical", required=True, type=Path, help="technical text or PDF file")
    read.add_argument("--novel", type=Path, help="full novel text file")
    read.add_argument(
        "--public-novel",
        choices=sorted(PUBLIC_NOVELS),
        help="use a downloaded public-domain novel text from sources/public",
    )
    read.add_argument(
        "--fetch",
        action="store_true",
        help="download the selected public-domain novel if it is missing",
    )
    read.add_argument("--sessions", type=int, default=8, help="number of dual-reading sessions")
    read.add_argument("--novel-title", help="display title for the novel")
    read.add_argument("--technical-title", help="display title for the technical source")
    read.add_argument("--novel-words", type=int, default=650, help="max words per novel passage")
    read.add_argument("--technical-words", type=int, default=420, help="max words per technical passage")
    read.add_argument("--format", choices=("markdown", "html"), help="output format; defaults from --out suffix")
    read.add_argument("--out", type=Path, help="output path")
    read.set_defaults(handler=run_read)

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


def run_fetch_public_novel(args: argparse.Namespace) -> int:
    path = fetch_public_novel(args.public_novel, args.directory)
    print(f"Wrote {path}")
    return 0


def run_fuse(args: argparse.Namespace) -> int:
    plan = create_fusion_plan_from_sources(
        source_a=args.source_a,
        source_b=args.source_b,
        sessions=args.sessions,
        source_a_title=args.title_a,
        source_b_title=args.title_b,
        source_a_words=args.words_a,
        source_b_words=args.words_b,
        source_a_label=args.label_a,
        source_b_label=args.label_b,
    )
    rendered = render_plan(plan, args.out, args.format)
    write_or_print(rendered, args.out)
    return 0


def run_read(args: argparse.Namespace) -> int:
    if bool(args.novel) == bool(args.public_novel):
        raise SystemExit("Choose exactly one novel source: --novel or --public-novel")

    if args.public_novel:
        novel_path = public_novel_path(args.public_novel)
        if not novel_path.exists():
            if not args.fetch:
                raise SystemExit(
                    f"{novel_path} is missing. Run fetch-public-novel first or pass --fetch."
                )
            novel_path = fetch_public_novel(args.public_novel)
        novel_title = args.novel_title or get_public_novel(args.public_novel).title
    else:
        novel_path = args.novel
        novel_title = args.novel_title

    plan = create_reading_plan_from_paths(
        novel_path=novel_path,
        technical_path=args.technical,
        sessions=args.sessions,
        novel_title=novel_title,
        technical_title=args.technical_title,
        novel_words=args.novel_words,
        technical_words=args.technical_words,
    )
    rendered = render_plan(plan, args.out, args.format)
    write_or_print(rendered, args.out)
    return 0


def render_plan(plan, output_path: Path | None, output_format: str | None) -> str:
    selected_format = output_format or format_from_path(output_path)
    if selected_format == "html":
        return render_reading_plan_html(plan)
    return render_reading_plan_markdown(plan)


def format_from_path(output_path: Path | None) -> str:
    if output_path and output_path.suffix.lower() in {".html", ".htm"}:
        return "html"
    return "markdown"


def write_or_print(markdown: str, output_path: Path | None) -> None:
    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(markdown, encoding="utf-8")
        print(f"Wrote {output_path}")
    else:
        sys.stdout.write(markdown)
