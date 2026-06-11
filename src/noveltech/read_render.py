from __future__ import annotations

from .models import ReadingPlan, ReadingSession, ReviewPrompt


def render_reading_plan_markdown(plan: ReadingPlan) -> str:
    lines: list[str] = [
        f"# {plan.title}",
        "",
        f"**{plan.source_a_label} track:** {plan.novel_title}",
        f"**{plan.source_b_label} track:** {plan.technical_title}",
        "",
        "> Read each session in order: first source, second source, bridge, notes, checks.",
        "",
    ]

    for session in plan.sessions:
        lines.extend(render_session(session))

    return "\n".join(lines)


def render_session(session: ReadingSession) -> list[str]:
    return [
        f"## Session {session.number}: {session.technical.title}",
        "",
        progress_line("First source", session.novel.start_percent, session.novel.end_percent),
        progress_line("Second source", session.technical.start_percent, session.technical.end_percent),
        "",
        "### First Source Passage",
        "",
        session.novel.text,
        "",
        "### Second Source Passage",
        "",
        session.technical.text,
        "",
        "### Bridge",
        "",
        session.bridge,
        "",
        "### Plain Notes",
        "",
        f"- {session.novel_guide}",
        f"- {session.technical_guide}",
        "",
        "### Checks",
        "",
        *render_prompts(session.checks),
        "",
    ]


def progress_line(label: str, start: float, end: float) -> str:
    return f"**{label} progress:** {start:.0f}% -> {end:.0f}%"


def render_prompts(prompts: tuple[ReviewPrompt, ...]) -> list[str]:
    return [f"- **{prompt.kind}:** {prompt.prompt}" for prompt in prompts]
