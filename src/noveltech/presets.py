from __future__ import annotations

from dataclasses import dataclass

from .models import StorySeed


@dataclass(frozen=True)
class PublicNovel:
    key: str
    seed: StorySeed
    gutenberg_url: str


PUBLIC_NOVELS: dict[str, StorySeed] = {
    "sherlock-holmes": StorySeed(
        title="Sherlock Holmes",
        protagonist="a sharp-eyed investigator",
        setting="foggy London rooms, trains, alleys, and quiet studies",
        tone="observant, deductive, and tense",
        premise=(
            "A difficult case unfolds through clues that only make sense when "
            "the investigator learns which hidden system controls the evidence."
        ),
    ),
    "alice": StorySeed(
        title="Alice's Adventures in Wonderland",
        protagonist="a curious child",
        setting="a rule-bending underground world of puzzles and odd courts",
        tone="playful, strange, and logical underneath the nonsense",
        premise=(
            "A curious traveler falls into a world where every conversation "
            "changes the rules, and survival depends on learning the pattern."
        ),
    ),
    "frankenstein": StorySeed(
        title="Frankenstein",
        protagonist="a driven experimenter",
        setting="laboratories, frozen landscapes, and rooms heavy with consequence",
        tone="gothic, reflective, and urgent",
        premise=(
            "An experiment crosses from theory into life, forcing its maker to "
            "understand the system they created before it harms everyone around it."
        ),
    ),
    "dracula": StorySeed(
        title="Dracula",
        protagonist="a group of determined investigators",
        setting="letters, diaries, ships, castles, and a threatened London",
        tone="suspenseful, documentary, and methodical",
        premise=(
            "A scattered group pieces together records and observations until "
            "a hidden mechanism behind the danger becomes visible."
        ),
    ),
    "moby-dick": StorySeed(
        title="Moby-Dick",
        protagonist="a reflective sailor",
        setting="a whaling ship crossing vast and dangerous seas",
        tone="philosophical, technical, and obsessive",
        premise=(
            "A voyage becomes a study of machines, labor, obsession, and the "
            "systems people build to chase what they do not understand."
        ),
    ),
    "treasure-island": StorySeed(
        title="Treasure Island",
        protagonist="a young adventurer",
        setting="an inn, a ship, and an island mapped by secrets",
        tone="adventurous, practical, and suspicious",
        premise=(
            "A map leads to danger, but the real treasure is learning how to "
            "read signals, incentives, and traps before acting."
        ),
    ),
    "pride-and-prejudice": StorySeed(
        title="Pride and Prejudice",
        protagonist="a perceptive observer of social systems",
        setting="drawing rooms, letters, estates, and carefully watched meetings",
        tone="witty, precise, and socially analytical",
        premise=(
            "Misread signals and hidden constraints shape every decision until "
            "the observer learns to distinguish surface behavior from real structure."
        ),
    ),
}

PUBLIC_NOVEL_SOURCES: dict[str, PublicNovel] = {
    "sherlock-holmes": PublicNovel(
        key="sherlock-holmes",
        seed=PUBLIC_NOVELS["sherlock-holmes"],
        gutenberg_url="https://www.gutenberg.org/files/1661/1661-0.txt",
    ),
    "alice": PublicNovel(
        key="alice",
        seed=PUBLIC_NOVELS["alice"],
        gutenberg_url="https://www.gutenberg.org/files/11/11-0.txt",
    ),
    "frankenstein": PublicNovel(
        key="frankenstein",
        seed=PUBLIC_NOVELS["frankenstein"],
        gutenberg_url="https://www.gutenberg.org/files/84/84-0.txt",
    ),
    "dracula": PublicNovel(
        key="dracula",
        seed=PUBLIC_NOVELS["dracula"],
        gutenberg_url="https://www.gutenberg.org/files/345/345-0.txt",
    ),
    "moby-dick": PublicNovel(
        key="moby-dick",
        seed=PUBLIC_NOVELS["moby-dick"],
        gutenberg_url="https://www.gutenberg.org/files/2701/2701-0.txt",
    ),
    "treasure-island": PublicNovel(
        key="treasure-island",
        seed=PUBLIC_NOVELS["treasure-island"],
        gutenberg_url="https://www.gutenberg.org/files/120/120-0.txt",
    ),
    "pride-and-prejudice": PublicNovel(
        key="pride-and-prejudice",
        seed=PUBLIC_NOVELS["pride-and-prejudice"],
        gutenberg_url="https://www.gutenberg.org/files/1342/1342-0.txt",
    ),
}


def public_novel_choices() -> list[tuple[str, StorySeed]]:
    return sorted(PUBLIC_NOVELS.items(), key=lambda item: item[1].title)


def get_public_novel(key: str) -> StorySeed:
    try:
        return PUBLIC_NOVELS[key]
    except KeyError as exc:
        choices = ", ".join(PUBLIC_NOVELS)
        raise KeyError(f"unknown public novel preset: {key}; choices: {choices}") from exc


def get_public_novel_source(key: str) -> PublicNovel:
    try:
        return PUBLIC_NOVEL_SOURCES[key]
    except KeyError as exc:
        choices = ", ".join(PUBLIC_NOVEL_SOURCES)
        raise KeyError(f"unknown public novel source: {key}; choices: {choices}") from exc


def choose_public_novel() -> StorySeed:
    choices = public_novel_choices()
    print("Choose a public-domain story preset:")
    for index, (key, seed) in enumerate(choices, start=1):
        print(f"  {index}. {seed.title} ({key})")

    while True:
        raw = input("Selection: ").strip()
        if raw in PUBLIC_NOVELS:
            return PUBLIC_NOVELS[raw]
        try:
            selected = int(raw)
        except ValueError:
            print("Enter a number from the list or a preset key.")
            continue
        if 1 <= selected <= len(choices):
            return choices[selected - 1][1]
        print("Selection out of range.")
