from __future__ import annotations

from .models import Concept, MixedBook, Scene, StorySeed
from .scheduler import choose_curriculum, closing_review, scene_checks


def mix_books(
    concepts: list[Concept],
    story_seed: StorySeed,
    chapter_count: int = 5,
) -> MixedBook:
    curriculum = choose_curriculum(concepts, chapter_count)
    scenes = tuple(
        make_scene(index + 1, concept, story_seed, chapter_count)
        for index, concept in enumerate(curriculum)
    )
    unique_concepts = list(dict.fromkeys(curriculum))

    return MixedBook(
        title=f"{story_seed.title}: A Learning Remix",
        story_seed=story_seed,
        scenes=scenes,
        closing_review=closing_review(unique_concepts),
    )


def make_scene(
    number: int,
    concept: Concept,
    seed: StorySeed,
    total: int,
) -> Scene:
    phase = scene_phase(number, total)
    title = f"Chapter {number}: {phase} of {concept.title}"
    narrative = narrative_for(number, concept, seed, phase)
    lesson = lesson_for(concept, seed)
    analogy = analogy_for(concept, seed)

    return Scene(
        number=number,
        title=title,
        concept=concept,
        narrative=narrative,
        lesson=lesson,
        analogy=analogy,
        checks=scene_checks(concept),
    )


def scene_phase(number: int, total: int) -> str:
    if number == 1:
        return "The Door"
    if number == total:
        return "The Test"
    if number % 3 == 0:
        return "The Turn"
    if number % 2 == 0:
        return "The Cost"
    return "The Pattern"


def narrative_for(
    number: int,
    concept: Concept,
    seed: StorySeed,
    phase: str,
) -> str:
    protagonist = seed.protagonist
    setting = seed.setting
    tone = seed.tone
    hook = seed.premise or f"{protagonist} enters {setting}."
    keyword = concept.keywords[0] if concept.keywords else concept.title.lower()

    if number == 1:
        return (
            f"{hook} In {setting}, {protagonist} finds a problem that refuses to "
            f"move until it is understood. The clue is {concept.title}: not a "
            f"definition on a page, but a lever in the world. The scene keeps a "
            f"{tone} mood while making {keyword} matter to the next choice."
        )

    return (
        f"{phase} begins when {protagonist} meets a new obstacle in {setting}. "
        f"The easy answer fails. To continue, {protagonist} treats "
        f"{concept.title} as a working rule, tests it against the obstacle, and "
        f"notices what changes when {keyword} is handled correctly."
    )


def lesson_for(concept: Concept, seed: StorySeed) -> str:
    return (
        f"Learning moment: {concept.summary} In story terms, {seed.protagonist} "
        f"does not memorize this idea; they use it to decide what to do next."
    )


def analogy_for(concept: Concept, seed: StorySeed) -> str:
    keywords = ", ".join(concept.keywords[:3]) if concept.keywords else "the core parts"
    return (
        f"Analogy: {concept.title} works like a map layer over {seed.setting}. "
        f"Without it, {seed.protagonist} sees events. With it, they see "
        f"relationships: {keywords}."
    )
