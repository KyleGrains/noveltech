# noveltech

`noveltech` fuses two sources into paired reading sessions. The original use
case is reading a lighter source beside a technical book, but the core tool
works with text, PDF, HTML, directories, and web pages.

The first version is dependency-free and deterministic. It does not call an AI
API; the generation engine is intentionally modular so a model-backed writer can
be added later.

PDF sources are supported when `pdftotext` is installed.

There are three modes:

- `fuse`: pair any two source files.
- `read`: divide a real novel text and a real technical source into parallel
  reading sessions.
- `mix`: generate a lighter themed study guide from a story seed and technical
  concepts.

## Run

From the repo root:

```bash
PYTHONPATH=src python3 -m noveltech fuse \
  --source-a examples/novel.txt \
  --source-b examples/technical.txt \
  --label-a Fiction \
  --label-b Systems \
  --sessions 3 \
  --out out/fusion.md
```

Pair a local novel PDF with an online course chapter:

```bash
PYTHONPATH=src python3 -m noveltech fuse \
  --source-a sources/twilight.pdf \
  --source-b https://mechatronicsystems-group.github.io/Integrated-Embedded-Systems/microcontroller-programming/chapter-9-interrupts.html \
  --label-a Light \
  --label-b Embedded \
  --title-a "Twilight" \
  --title-b "Chapter 9: Interrupts" \
  --sessions 8 \
  --out out/twilight-interrupts-feed.html
```

When `--out` ends in `.html`, `fuse` writes a browser-readable page with
separate source panels and preserved paragraph/list/code structure. Use
`--format markdown` if you want Markdown even with another extension.

Generated feeds can include excerpts from your local sources, so keep `out/`
private when using books you do not have rights to redistribute.

The public-domain novel helper can download a text and pair it with a technical
PDF:

```bash
PYTHONPATH=src python3 -m noveltech public-novels

PYTHONPATH=src python3 -m noveltech fetch-public-novel \
  --public-novel sherlock-holmes

PYTHONPATH=src python3 -m noveltech read \
  --technical ldd3/ch06.pdf \
  --public-novel sherlock-holmes \
  --sessions 8 \
  --out out/ldd3-ch06-sherlock-read.md
```

The `read` output includes real novel passages, real technical passages, a plain
bridge, and checks for each session.

You can also call it from Python:

```python
from pathlib import Path

from noveltech import create_fusion_plan_from_paths, render_reading_plan_markdown

plan = create_fusion_plan_from_paths(
    Path("source-a.txt"),
    Path("source-b.pdf"),
    sessions=6,
    source_a_label="Fiction",
    source_b_label="Kernel Notes",
)

markdown = render_reading_plan_markdown(plan)
```

The older themed study-guide mode is still available:

```bash
PYTHONPATH=src python3 -m noveltech mix \
  --technical examples/technical.txt \
  --novel examples/novel.txt \
  --chapters 3
```

Use a built-in public-domain story preset:

```bash
PYTHONPATH=src python3 -m noveltech public-novels

PYTHONPATH=src python3 -m noveltech mix \
  --technical ldd3/ch06.pdf \
  --public-novel sherlock-holmes \
  --chapters 6 \
  --out out/ldd3-ch06-sherlock.md
```

Or choose from an interactive list:

```bash
PYTHONPATH=src python3 -m noveltech mix \
  --technical ldd3/ch06.pdf \
  --choose-public-novel \
  --chapters 6 \
  --out out/session.md
```

Write to a file:

```bash
PYTHONPATH=src python3 -m noveltech mix \
  --technical examples/technical.txt \
  --novel examples/novel.txt \
  --chapters 3 \
  --out out/session.md
```

## Shape

- `sources.py`: load text, PDF, HTML, directory, and URL sources
- `ingest.py`: extract concepts/story seed from loaded text
- `models.py`: shared dataclasses
- `scheduler.py`: choose concept order and review prompts
- `mixer.py`: weave story scenes with technical concepts
- `reader.py`: build generic two-source fusion plans
- `read_render.py`: render paired reading plans
- `html_render.py`: render browser-readable paired reading pages
- `render.py`: output Markdown
- `cli.py`: command-line interface

Use excerpts, notes, or books you have the right to process. For copyrighted
novels, prefer a short premise, your own summary, or public-domain source text.
