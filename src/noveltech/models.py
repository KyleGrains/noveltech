from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Concept:
    id: str
    title: str
    summary: str
    source_excerpt: str
    keywords: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class StorySeed:
    title: str
    protagonist: str
    setting: str
    tone: str
    premise: str


@dataclass(frozen=True)
class ReviewPrompt:
    kind: str
    prompt: str


@dataclass(frozen=True)
class Scene:
    number: int
    title: str
    concept: Concept
    narrative: str
    lesson: str
    analogy: str
    checks: tuple[ReviewPrompt, ...]


@dataclass(frozen=True)
class MixedBook:
    title: str
    story_seed: StorySeed
    scenes: tuple[Scene, ...]
    closing_review: tuple[ReviewPrompt, ...]
