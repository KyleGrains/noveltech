# noveltech

`noveltech` turns technical reading notes into novel-style learning chapters.
Give it a technical text and a story premise or excerpt, and it produces a
Markdown reading session with scenes, lesson moments, analogies, recaps, and
quick checks.

The first version is dependency-free and deterministic. It does not call an AI
API; the generation engine is intentionally modular so a model-backed writer can
be added later.

PDF technical sources are supported when `pdftotext` is installed.

## Run

From the repo root:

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

- `ingest.py`: read files and extract concepts/story seed
- `models.py`: shared dataclasses
- `scheduler.py`: choose concept order and review prompts
- `mixer.py`: weave story scenes with technical concepts
- `render.py`: output Markdown
- `cli.py`: command-line interface

Use excerpts, notes, or books you have the right to process. For copyrighted
novels, prefer a short premise, your own summary, or public-domain source text.
