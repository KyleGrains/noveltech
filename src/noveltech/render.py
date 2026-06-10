from __future__ import annotations

from .models import MixedBook, ReviewPrompt, Scene


def render_markdown(book: MixedBook) -> str:
    lines: list[str] = []
    lines.append(f"# {book.title}")
    lines.append("")
    lines.append(f"**Story:** {book.story_seed.title}")
    lines.append(f"**Protagonist:** {book.story_seed.protagonist}")
    lines.append(f"**Setting:** {book.story_seed.setting}")
    lines.append(f"**Tone:** {book.story_seed.tone}")
    lines.append("")
    lines.append("> Read this as a study companion, not a replacement for the source book.")
    lines.append("")

    for scene in book.scenes:
        lines.extend(render_scene(scene))

    lines.append("## Closing Review")
    lines.append("")
    lines.extend(render_prompts(book.closing_review))
    lines.append("")
    return "\n".join(lines)


def render_scene(scene: Scene) -> list[str]:
    lines = [
        f"## {scene.title}",
        "",
        scene.narrative,
        "",
        f"### Concept: {scene.concept.title}",
        "",
        scene.lesson,
        "",
        scene.analogy,
        "",
        "### Quick Check",
        "",
    ]
    lines.extend(render_prompts(scene.checks))
    lines.extend(
        [
            "",
            "<details>",
            "<summary>Source excerpt</summary>",
            "",
            scene.concept.source_excerpt,
            "",
            "</details>",
            "",
        ]
    )
    return lines


def render_prompts(prompts: tuple[ReviewPrompt, ...]) -> list[str]:
    return [f"- **{prompt.kind}:** {prompt.prompt}" for prompt in prompts]
