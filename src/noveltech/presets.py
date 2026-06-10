from __future__ import annotations

from .models import StorySeed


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


def public_novel_choices() -> list[tuple[str, StorySeed]]:
    return sorted(PUBLIC_NOVELS.items(), key=lambda item: item[1].title)


def get_public_novel(key: str) -> StorySeed:
    try:
        return PUBLIC_NOVELS[key]
    except KeyError as exc:
        choices = ", ".join(PUBLIC_NOVELS)
        raise KeyError(f"unknown public novel preset: {key}; choices: {choices}") from exc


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
