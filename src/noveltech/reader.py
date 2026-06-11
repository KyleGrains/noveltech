from __future__ import annotations

import re
from pathlib import Path
from urllib.request import urlopen

from .ingest import (
    concept_title,
    extract_keywords,
    first_sentence,
    normalize_space,
    read_source_text,
    semantic_blocks,
    split_paragraphs,
)
from .models import Passage, ReadingPlan, ReadingSession, ReviewPrompt
from .presets import get_public_novel_source
from .sources import load_source


def public_novel_path(key: str, directory: Path = Path("sources/public")) -> Path:
    return directory / f"{key}.txt"


def fetch_public_novel(key: str, directory: Path = Path("sources/public")) -> Path:
    source = get_public_novel_source(key)
    target = public_novel_path(key, directory)
    target.parent.mkdir(parents=True, exist_ok=True)
    with urlopen(source.gutenberg_url, timeout=30) as response:
        content = response.read().decode("utf-8", errors="replace")
    target.write_text(content, encoding="utf-8")
    return target


def create_reading_plan(
    novel_text: str,
    technical_text: str,
    novel_title: str,
    technical_title: str,
    sessions: int,
    novel_words: int = 650,
    technical_words: int = 420,
    source_a_label: str = "Novel",
    source_b_label: str = "Technical",
) -> ReadingPlan:
    if sessions <= 0:
        raise ValueError("sessions must be positive")

    novel_passages = extract_novel_passages(
        novel_text,
        sessions,
        words_per_passage=novel_words,
    )
    technical_passages = extract_technical_passages(
        technical_text,
        sessions,
        words_per_passage=technical_words,
    )

    reading_sessions = tuple(
        make_session(index + 1, novel, technical)
        for index, (novel, technical) in enumerate(zip(novel_passages, technical_passages))
    )

    return ReadingPlan(
        title=f"{novel_title} + {technical_title}",
        novel_title=novel_title,
        technical_title=technical_title,
        sessions=reading_sessions,
        source_a_label=source_a_label,
        source_b_label=source_b_label,
    )


def create_reading_plan_from_paths(
    novel_path: Path,
    technical_path: Path,
    sessions: int,
    novel_title: str | None = None,
    technical_title: str | None = None,
    novel_words: int = 650,
    technical_words: int = 420,
    source_a_label: str = "Novel",
    source_b_label: str = "Technical",
) -> ReadingPlan:
    novel_text = read_source_text(novel_path)
    technical_text = read_source_text(technical_path)
    return create_reading_plan(
        novel_text=novel_text,
        technical_text=technical_text,
        novel_title=novel_title or title_from_path(novel_path),
        technical_title=technical_title or title_from_path(technical_path),
        sessions=sessions,
        novel_words=novel_words,
        technical_words=technical_words,
        source_a_label=source_a_label,
        source_b_label=source_b_label,
    )


def create_fusion_plan(
    source_a_text: str,
    source_b_text: str,
    source_a_title: str,
    source_b_title: str,
    sessions: int,
    source_a_words: int = 650,
    source_b_words: int = 420,
    source_a_label: str = "Source A",
    source_b_label: str = "Source B",
) -> ReadingPlan:
    return create_reading_plan(
        novel_text=source_a_text,
        technical_text=source_b_text,
        novel_title=source_a_title,
        technical_title=source_b_title,
        sessions=sessions,
        novel_words=source_a_words,
        technical_words=source_b_words,
        source_a_label=source_a_label,
        source_b_label=source_b_label,
    )


def create_fusion_plan_from_paths(
    source_a_path: Path,
    source_b_path: Path,
    sessions: int,
    source_a_title: str | None = None,
    source_b_title: str | None = None,
    source_a_words: int = 650,
    source_b_words: int = 420,
    source_a_label: str = "Source A",
    source_b_label: str = "Source B",
) -> ReadingPlan:
    return create_fusion_plan_from_sources(
        source_a=source_a_path,
        source_b=source_b_path,
        sessions=sessions,
        source_a_title=source_a_title,
        source_b_title=source_b_title,
        source_a_words=source_a_words,
        source_b_words=source_b_words,
        source_a_label=source_a_label,
        source_b_label=source_b_label,
    )


def create_fusion_plan_from_sources(
    source_a: str | Path,
    source_b: str | Path,
    sessions: int,
    source_a_title: str | None = None,
    source_b_title: str | None = None,
    source_a_words: int = 650,
    source_b_words: int = 420,
    source_a_label: str = "Source A",
    source_b_label: str = "Source B",
) -> ReadingPlan:
    source_a_document = load_source(source_a)
    source_b_document = load_source(source_b)
    return create_fusion_plan(
        source_a_text=source_a_document.text,
        source_b_text=source_b_document.text,
        source_a_title=source_a_title or source_a_document.title,
        source_b_title=source_b_title or source_b_document.title,
        sessions=sessions,
        source_a_words=source_a_words,
        source_b_words=source_b_words,
        source_a_label=source_a_label,
        source_b_label=source_b_label,
    )


def extract_novel_passages(
    text: str,
    count: int,
    words_per_passage: int = 650,
) -> tuple[Passage, ...]:
    cleaned = strip_gutenberg_boilerplate(text)
    paragraphs = [paragraph for paragraph in split_paragraphs(cleaned) if len(paragraph.split()) >= 8]
    return tuple(
        Passage(
            title=f"Novel Passage {index + 1}",
            text=passage,
            start_percent=start,
            end_percent=end,
        )
        for index, (passage, start, end) in enumerate(group_evenly(paragraphs, count, words_per_passage))
    )


def extract_technical_passages(
    text: str,
    count: int,
    words_per_passage: int = 420,
) -> tuple[Passage, ...]:
    blocks = [
        block
        for block in semantic_blocks(split_paragraphs(text))
        if len(block.split()) >= 10
    ]
    grouped = group_evenly(blocks, count, words_per_passage)
    passages: list[Passage] = []
    for index, (passage, start, end) in enumerate(grouped):
        title = concept_title(passage) or f"Technical Passage {index + 1}"
        passages.append(
            Passage(
                title=title,
                text=passage,
                start_percent=start,
                end_percent=end,
            )
        )
    return tuple(passages)


def make_session(number: int, novel: Passage, technical: Passage) -> ReadingSession:
    technical_keywords = extract_keywords(technical.text, limit=4)
    novel_keywords = extract_keywords(novel.text, limit=4)
    bridge = bridge_text(novel, technical, novel_keywords, technical_keywords)
    return ReadingSession(
        number=number,
        novel=novel,
        technical=technical,
        bridge=bridge,
        novel_guide=novel_guide(novel, novel_keywords),
        technical_guide=technical_guide(technical, technical_keywords),
        checks=(
            ReviewPrompt(
                kind="source-a",
                prompt="What changed or stood out in the first source passage?",
            ),
            ReviewPrompt(
                kind="source-b",
                prompt=f"Explain {technical.title} in plain language.",
            ),
            ReviewPrompt(
                kind="bridge",
                prompt="What connection makes the second source easier to remember?",
            ),
        ),
    )


def bridge_text(
    novel: Passage,
    technical: Passage,
    novel_keywords: tuple[str, ...],
    technical_keywords: tuple[str, ...],
) -> str:
    novel_focus = ", ".join(novel_keywords[:3]) or "the scene"
    technical_focus = ", ".join(technical_keywords[:3]) or technical.title
    return (
        f"Read the novel first for situation and attention: {novel_focus}. "
        f"Then read the technical section as a mechanism: {technical_focus}. "
        f"The pairing is not about matching plot to technology exactly; it is about "
        f"keeping a story image in mind while the technical rule becomes concrete."
    )


def novel_guide(passage: Passage, keywords: tuple[str, ...]) -> str:
    focus = ", ".join(keywords[:4]) or "who acts, what changes, and why it matters"
    return (
        f"Plain guide: do not worry about older wording. Track {focus}. "
        f"The passage starts around {passage.start_percent:.0f}% of the novel slice and "
        f"ends around {passage.end_percent:.0f}%."
    )


def technical_guide(passage: Passage, keywords: tuple[str, ...]) -> str:
    focus = ", ".join(keywords[:4]) or passage.title.lower()
    return (
        f"Plain guide: this section is mainly about {passage.title}. "
        f"Watch for these terms: {focus}. "
        f"Core sentence: {first_sentence(passage.text, max_chars=220)}"
    )


def group_evenly(
    paragraphs: list[str],
    count: int,
    words_per_group: int,
) -> list[tuple[str, float, float]]:
    if not paragraphs:
        return [("", 0.0, 0.0) for _ in range(count)]

    groups: list[tuple[str, float, float]] = []
    total = len(paragraphs)
    cursor = 0
    for index in range(count):
        if cursor >= total:
            groups.append(("", 100.0, 100.0))
            continue
        target = round((index + 1) * total / count)
        target = min(total, max(target, cursor + 1))
        selected = paragraphs[cursor:target]
        passage = trim_to_words("\n\n".join(selected), words_per_group)
        start = (cursor / total) * 100
        end = (target / total) * 100
        groups.append((passage, start, end))
        cursor = target
    return groups


def trim_to_words(text: str, max_words: int) -> str:
    blocks = [normalize_space(block) for block in re.split(r"\n\s*\n+", text) if normalize_space(block)]
    trimmed_blocks: list[str] = []
    words_remaining = max_words

    for block in blocks:
        words = block.split()
        if not words:
            continue
        if len(words) <= words_remaining:
            trimmed_blocks.append(block)
            words_remaining -= len(words)
            continue

        if words_remaining > 0:
            trimmed_blocks.append(" ".join(words[:words_remaining]).rstrip() + " ...")
        break

    return "\n\n".join(trimmed_blocks)


def strip_gutenberg_boilerplate(text: str) -> str:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    start_match = re.search(r"\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*", normalized, re.IGNORECASE | re.DOTALL)
    if start_match:
        normalized = normalized[start_match.end() :]
    end_match = re.search(r"\*\*\*\s*END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*", normalized, re.IGNORECASE | re.DOTALL)
    if end_match:
        normalized = normalized[: end_match.start()]
    return normalized.strip()


def title_from_path(path: Path) -> str:
    title = path.stem.replace("-", " ").replace("_", " ")
    return " ".join(part.capitalize() for part in title.split())
