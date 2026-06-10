from __future__ import annotations

from .models import Concept, ReviewPrompt


def choose_curriculum(concepts: list[Concept], chapter_count: int) -> list[Concept]:
    if chapter_count <= 0:
        raise ValueError("chapter_count must be positive")
    if not concepts:
        raise ValueError("at least one concept is required")

    selected: list[Concept] = []
    for index in range(chapter_count):
        selected.append(concepts[index % len(concepts)])
    return selected


def scene_checks(concept: Concept) -> tuple[ReviewPrompt, ...]:
    return (
        ReviewPrompt(
            kind="recall",
            prompt=f"State the main idea of {concept.title} in one sentence.",
        ),
        ReviewPrompt(
            kind="apply",
            prompt=f"Where did the scene use {concept.title} as a decision rule?",
        ),
    )


def closing_review(concepts: list[Concept]) -> tuple[ReviewPrompt, ...]:
    prompts: list[ReviewPrompt] = []
    for concept in concepts:
        prompts.append(
            ReviewPrompt(
                kind="explain",
                prompt=f"Explain {concept.title} without using the source wording.",
            )
        )
    prompts.append(
        ReviewPrompt(
            kind="transfer",
            prompt="Pick one idea and invent a new scene where it solves a problem.",
        )
    )
    return tuple(prompts)
