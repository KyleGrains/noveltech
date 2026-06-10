from __future__ import annotations

import re
from pathlib import Path

from .models import Concept, StorySeed

DEFINITION_MARKERS = (
    " is ",
    " are ",
    " means ",
    " refers to ",
    " describes ",
    " allows ",
    " enables ",
    " because ",
    " therefore ",
    " when ",
)

STOPWORDS = {
    "about",
    "after",
    "again",
    "also",
    "because",
    "before",
    "between",
    "could",
    "from",
    "into",
    "more",
    "only",
    "that",
    "their",
    "then",
    "there",
    "these",
    "this",
    "through",
    "with",
    "would",
}


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def split_paragraphs(text: str) -> list[str]:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    parts = re.split(r"\n\s*\n+", normalized)
    return [normalize_space(part) for part in parts if normalize_space(part)]


def extract_concepts(text: str, limit: int = 8) -> list[Concept]:
    paragraphs = semantic_blocks(split_paragraphs(text))
    scored = sorted(
        ((score_paragraph(paragraph), index, paragraph) for index, paragraph in enumerate(paragraphs)),
        reverse=True,
    )
    concepts: list[Concept] = []

    for _, index, paragraph in scored:
        if len(concepts) >= limit:
            break
        title = concept_title(paragraph)
        if not title:
            continue
        concepts.append(
            Concept(
                id=f"c{index + 1}",
                title=title,
                summary=first_sentence(paragraph, max_chars=260),
                source_excerpt=truncate(paragraph, 420),
                keywords=extract_keywords(paragraph),
            )
        )

    if not concepts and paragraphs:
        paragraph = paragraphs[0]
        concepts.append(
            Concept(
                id="c1",
                title=concept_title(paragraph) or "Core idea",
                summary=first_sentence(paragraph, max_chars=260),
                source_excerpt=truncate(paragraph, 420),
                keywords=extract_keywords(paragraph),
            )
        )

    return concepts


def semantic_blocks(paragraphs: list[str]) -> list[str]:
    blocks: list[str] = []
    index = 0
    while index < len(paragraphs):
        paragraph = paragraphs[index]
        if paragraph.endswith(":") and index + 1 < len(paragraphs):
            blocks.append(f"{paragraph} {paragraphs[index + 1]}")
            index += 2
        else:
            blocks.append(paragraph)
            index += 1
    return blocks


def extract_story_seed(text: str) -> StorySeed:
    fields = parse_frontmatter_like_fields(text)
    paragraphs = split_paragraphs(text)

    title = fields.get("title") or first_short_line(text) or "The Learning Journey"
    protagonist = fields.get("protagonist") or "the apprentice"
    setting = fields.get("setting") or infer_setting(text)
    tone = fields.get("tone") or "curious and reflective"
    premise = fields.get("premise") or (paragraphs[0] if paragraphs else "")

    return StorySeed(
        title=title,
        protagonist=protagonist,
        setting=setting,
        tone=tone,
        premise=truncate(normalize_space(premise), 360),
    )


def parse_frontmatter_like_fields(text: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip().lower()
        if key in {"title", "protagonist", "setting", "tone", "premise"}:
            fields[key] = value.strip()
    return fields


def score_paragraph(paragraph: str) -> int:
    lower = paragraph.lower()
    score = 0
    score += min(len(paragraph) // 90, 8)
    score += sum(3 for marker in DEFINITION_MARKERS if marker in lower)
    score += 3 if any(char.isdigit() for char in paragraph) else 0
    score += 3 if ":" in paragraph else 0
    score -= 5 if len(paragraph) < 70 else 0
    return score


def concept_title(paragraph: str) -> str:
    if ":" in paragraph:
        before, after = paragraph.split(":", 1)
        if 1 <= len(before.split()) <= 8:
            return title_case(before)
        paragraph = after

    sentence = first_sentence(paragraph, max_chars=90)
    match = re.match(r"([A-Z][A-Za-z0-9 -]{2,50})\s+(is|are|means|refers to)", sentence)
    if match:
        return title_case(match.group(1))

    keywords = extract_keywords(paragraph)
    if keywords:
        return title_case(" ".join(keywords[:3]))
    return ""


def first_sentence(text: str, max_chars: int = 240) -> str:
    match = re.search(r"(.+?[.!?])(\s|$)", text)
    sentence = match.group(1) if match else text
    return truncate(normalize_space(sentence), max_chars)


def first_short_line(text: str) -> str | None:
    for raw_line in text.splitlines():
        line = raw_line.strip().strip("#")
        if 3 <= len(line) <= 80 and ":" not in line:
            return line
    return None


def infer_setting(text: str) -> str:
    lower = text.lower()
    if "ship" in lower or "sea" in lower:
        return "a restless ship at the edge of a storm"
    if "city" in lower or "street" in lower:
        return "a city full of hidden systems"
    if "forest" in lower or "mountain" in lower:
        return "a wilderness where every path teaches a rule"
    if "school" in lower or "library" in lower:
        return "a library where books behave like machines"
    return "a strange place where every obstacle is a lesson"


def extract_keywords(text: str, limit: int = 8) -> tuple[str, ...]:
    words = re.findall(r"[A-Za-z][A-Za-z0-9-]{3,}", text.lower())
    counts: dict[str, int] = {}
    for word in words:
        if word in STOPWORDS:
            continue
        counts[word] = counts.get(word, 0) + 1
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return tuple(word for word, _ in ranked[:limit])


def title_case(text: str) -> str:
    return " ".join(part.capitalize() for part in normalize_space(text).split())


def normalize_space(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def truncate(text: str, max_chars: int) -> str:
    if len(text) <= max_chars:
        return text
    return text[: max_chars - 1].rstrip() + "..."
