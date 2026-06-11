from __future__ import annotations

from html import escape
import textwrap

from .models import ReadingPlan, ReadingSession


def render_reading_plan_html(plan: ReadingPlan) -> str:
    sessions = "\n".join(render_session_html(plan, session) for session in plan.sessions)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(plan.title)}</title>
  <style>
    :root {{
      color-scheme: light;
      --bg: #f7f5f0;
      --paper: #fffdf7;
      --ink: #22211d;
      --muted: #665f54;
      --line: #d9d1c3;
      --accent: #1f6b62;
      --accent-soft: #e4f0ed;
      --code-bg: #20231f;
      --code-ink: #f2f0e9;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--ink);
      font-family: ui-serif, Georgia, Cambria, "Times New Roman", serif;
      line-height: 1.62;
    }}
    main {{
      width: min(1120px, calc(100% - 32px));
      margin: 0 auto;
      padding: 40px 0 80px;
    }}
    header {{
      border-bottom: 1px solid var(--line);
      margin-bottom: 28px;
      padding-bottom: 18px;
    }}
    h1, h2, h3, h4, h5, h6 {{
      font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      letter-spacing: 0;
      line-height: 1.2;
    }}
    h1 {{ font-size: clamp(2rem, 4vw, 3.2rem); margin: 0 0 12px; }}
    h2 {{ font-size: 1.35rem; margin: 0 0 10px; }}
    h3 {{ color: var(--muted); font-size: 0.9rem; margin: 0 0 14px; text-transform: uppercase; }}
    h4 {{ font-size: 1.05rem; margin: 1.1rem 0 0.4rem; }}
    h5, h6 {{ font-size: 1rem; margin: 1rem 0 0.35rem; }}
    p {{ margin: 0 0 1rem; }}
    ul {{ margin: 0 0 1rem; padding-left: 1.25rem; }}
    li + li {{ margin-top: 0.35rem; }}
    blockquote {{
      margin: 16px 0 0;
      border-left: 4px solid var(--accent);
      background: var(--accent-soft);
      padding: 12px 16px;
    }}
    pre {{
      background: var(--code-bg);
      color: var(--code-ink);
      overflow-x: auto;
      padding: 14px 16px;
      white-space: pre-wrap;
    }}
    code {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace;
      font-size: 0.9rem;
    }}
    .meta {{
      color: var(--muted);
      display: flex;
      flex-wrap: wrap;
      gap: 8px 18px;
      font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 0.95rem;
    }}
    .session {{
      border-bottom: 1px solid var(--line);
      padding: 30px 0;
    }}
    .progress {{
      color: var(--muted);
      display: flex;
      flex-wrap: wrap;
      gap: 8px 18px;
      font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 0.9rem;
      margin-bottom: 16px;
    }}
    .tracks {{
      display: grid;
      gap: 16px;
      grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
      align-items: start;
    }}
    .track, .notes {{
      background: var(--paper);
      border: 1px solid var(--line);
      padding: 18px;
    }}
    .track-body {{
      max-height: 68vh;
      overflow: auto;
      padding-right: 4px;
    }}
    .notes {{
      margin-top: 16px;
    }}
    @media (max-width: 820px) {{
      .tracks {{ grid-template-columns: 1fr; }}
      .track-body {{ max-height: none; }}
    }}
  </style>
</head>
<body>
  <main>
    <header>
      <h1>{escape(plan.title)}</h1>
      <div class="meta">
        <span><strong>{escape(plan.source_a_label)}:</strong> {escape(plan.novel_title)}</span>
        <span><strong>{escape(plan.source_b_label)}:</strong> {escape(plan.technical_title)}</span>
      </div>
      <blockquote>Read each session in order: first source, second source, bridge, notes, checks.</blockquote>
    </header>
    {sessions}
  </main>
</body>
</html>
"""


def render_session_html(plan: ReadingPlan, session: ReadingSession) -> str:
    checks = "\n".join(
        f"<li><strong>{escape(prompt.kind)}:</strong> {escape(prompt.prompt)}</li>"
        for prompt in session.checks
    )
    return f"""<section class="session">
  <h2>Session {session.number}: {escape(session.technical.title)}</h2>
  <div class="progress">
    <span>{escape(plan.source_a_label)} progress: {session.novel.start_percent:.0f}% -> {session.novel.end_percent:.0f}%</span>
    <span>{escape(plan.source_b_label)} progress: {session.technical.start_percent:.0f}% -> {session.technical.end_percent:.0f}%</span>
  </div>
  <div class="tracks">
    <article class="track">
      <h3>{escape(plan.source_a_label)} Passage</h3>
      <div class="track-body">
        {render_text_blocks(session.novel.text)}
      </div>
    </article>
    <article class="track">
      <h3>{escape(plan.source_b_label)} Passage</h3>
      <div class="track-body">
        {render_text_blocks(session.technical.text)}
      </div>
    </article>
  </div>
  <section class="notes">
    <h3>Bridge</h3>
    <p>{escape(session.bridge)}</p>
    <h3>Plain Notes</h3>
    <ul>
      <li>{escape(session.novel_guide)}</li>
      <li>{escape(session.technical_guide)}</li>
    </ul>
    <h3>Checks</h3>
    <ul>
      {checks}
    </ul>
  </section>
</section>"""


def render_text_blocks(text: str) -> str:
    html_blocks: list[str] = []
    paragraph: list[str] = []
    list_items: list[str] = []
    code_lines: list[str] = []
    in_code = False

    def flush_paragraph() -> None:
        if paragraph:
            html_blocks.append(f"<p>{escape(' '.join(paragraph))}</p>")
            paragraph.clear()

    def flush_list() -> None:
        if list_items:
            items = "".join(f"<li>{escape(item)}</li>" for item in list_items)
            html_blocks.append(f"<ul>{items}</ul>")
            list_items.clear()

    def flush_code() -> None:
        if code_lines:
            code = textwrap.dedent(chr(10).join(code_lines)).strip("\n")
            html_blocks.append(f"<pre><code>{escape(code)}</code></pre>")
            code_lines.clear()

    for raw_line in text.replace("\r\n", "\n").replace("\r", "\n").splitlines():
        line = raw_line.strip()
        if line.startswith("```"):
            if in_code:
                flush_code()
                in_code = False
            else:
                flush_paragraph()
                flush_list()
                in_code = True
            continue

        if in_code:
            code_lines.append(raw_line.rstrip())
            continue

        if not line:
            flush_paragraph()
            flush_list()
            continue

        if line.startswith("#"):
            heading = line.lstrip("#").strip()
            if heading:
                flush_paragraph()
                flush_list()
                level = min(line.count("#"), 3) + 3
                html_blocks.append(f"<h{level}>{escape(heading)}</h{level}>")
                continue

        if line.startswith("- "):
            flush_paragraph()
            list_items.append(line[2:].strip())
            continue

        paragraph.append(line)

    flush_code()
    flush_paragraph()
    flush_list()
    return "\n".join(html_blocks)
