from __future__ import annotations

import re
import shutil
import subprocess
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

PROSE_STARTERS = {
    "a",
    "although",
    "an",
    "another",
    "applications",
    "before",
    "but",
    "each",
    "for",
    "how",
    "if",
    "in",
    "many",
    "most",
    "now",
    "once",
    "sometimes",
    "the",
    "this",
    "to",
    "user",
    "we",
    "what",
    "when",
}


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def read_source_text(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        return read_pdf_text(path)
    return read_text(path)


def read_pdf_text(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(path)
    if shutil.which("pdftotext") is None:
        raise RuntimeError("pdftotext is required to read PDF sources")

    result = subprocess.run(
        ["pdftotext", "-layout", str(path), "-"],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    return clean_pdf_text(result.stdout)


def split_paragraphs(text: str) -> list[str]:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    parts = re.split(r"\n\s*\n+", normalized)
    return [normalize_space(part) for part in parts if normalize_space(part)]


def extract_concepts(text: str, limit: int = 8) -> list[Concept]:
    paragraphs = semantic_blocks(split_paragraphs(text))
    ranked = rank_blocks(paragraphs)
    concepts: list[Concept] = []

    for index, paragraph in ranked:
        if len(concepts) >= limit:
            break
        if is_code_like(paragraph):
            continue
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


def clean_pdf_text(text: str) -> str:
    cleaned_lines: list[str] = []
    for raw_line in text.replace("\f", "\n").splitlines():
        line = raw_line.strip()
        if not line:
            cleaned_lines.append("")
            continue
        if re.match(r"^,ch\d+\.", line):
            continue
        if line.isdigit():
            continue
        if "This is the Title of the Book" in line:
            continue
        if line.startswith("Copyright "):
            continue
        if re.match(r"^\d+\s*\|\s*Chapter\s+\d+", line, flags=re.IGNORECASE):
            continue
        if re.match(r"^[A-Za-z0-9 _-]+\|\s*\d+$", line):
            continue
        cleaned_lines.append(raw_line)
    return "\n".join(cleaned_lines)


def rank_blocks(paragraphs: list[str]) -> list[tuple[int, str]]:
    heading_led = [
        (index, paragraph)
        for index, paragraph in enumerate(paragraphs)
        if heading_prefix(paragraph) and not is_code_like(paragraph)
    ]
    body_led = [
        (score_paragraph(paragraph), index, paragraph)
        for index, paragraph in enumerate(paragraphs)
        if not heading_prefix(paragraph) and not is_code_like(paragraph)
    ]
    body_led.sort(key=lambda item: (-item[0], item[1]))
    return heading_led + [(index, paragraph) for _, index, paragraph in body_led]


def semantic_blocks(paragraphs: list[str]) -> list[str]:
    blocks: list[str] = []
    index = 0
    while index < len(paragraphs):
        paragraph = paragraphs[index]
        if is_heading(paragraph) and index + 1 < len(paragraphs):
            heading = paragraph.rstrip(":")
            blocks.append(f"{heading}: {paragraphs[index + 1]}")
            index += 2
        else:
            blocks.append(paragraph)
            index += 1
    return blocks


def is_heading(paragraph: str) -> bool:
    stripped = paragraph.strip().rstrip(":")
    words = stripped.split()
    if not 1 <= len(words) <= 7:
        return False
    if len(stripped) > 80:
        return False
    if re.search(r"[.!?;]$", stripped):
        return False
    if re.search(r"[(){}=#*_|]", stripped):
        return False
    if stripped.lower().startswith(("chapter ", "page ")):
        return False
    if stripped.lower().startswith(("case ", "return ", "if ", "else ", "for ", "while ")):
        return False
    return True


def is_code_like(paragraph: str) -> bool:
    stripped = paragraph.strip()
    lowered = stripped.lower()
    if lowered.startswith(
        (
            "case ",
            "#define",
            "return ",
            "if ",
            "else ",
            "for ",
            "while ",
            "switch ",
            "struct ",
            "int ",
            "void ",
        )
    ):
        return True
    code_marks = sum(stripped.count(mark) for mark in (";", "{", "}", "=", "/*", "*/"))
    if code_marks >= 2 and len(stripped) < 500:
        return True
    if re.search(r"\b[A-Z][A-Z0-9_]{4,}\b", stripped) and code_marks:
        return True
    return False


def heading_prefix(paragraph: str) -> str:
    if ":" not in paragraph:
        return inline_heading_prefix(paragraph)
    before, _ = paragraph.split(":", 1)
    return before if is_heading(before) else inline_heading_prefix(paragraph)


def inline_heading_prefix(paragraph: str) -> str:
    words = paragraph.split()
    max_heading_words = min(7, len(words) - 1)
    for split_at in range(1, max_heading_words + 1):
        left = " ".join(words[:split_at])
        right_raw = words[split_at].strip(".,;:()[]")
        right = right_raw.lower()
        if is_heading(left) and right in PROSE_STARTERS and right_raw[:1].isupper():
            return left.rstrip(":")
    return ""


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
    inline_heading = inline_heading_prefix(paragraph)
    if inline_heading:
        return title_case(inline_heading)

    if ":" in paragraph:
        before, after = paragraph.split(":", 1)
        if is_heading(before):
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
    return " ".join(title_word(part) for part in normalize_space(text).split())


def title_word(word: str) -> str:
    special = {
        "ioctl": "ioctl",
        "i/o": "I/O",
    }
    lowered = word.lower()
    if lowered in special:
        return special[lowered]
    if any(separator in word for separator in ("/", "_")):
        return word.upper() if word.upper() == word else word
    if word.upper() == word and len(word) <= 5:
        return word
    return word.capitalize()


def normalize_space(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def truncate(text: str, max_chars: int) -> str:
    if len(text) <= max_chars:
        return text
    return text[: max_chars - 1].rstrip() + "..."
