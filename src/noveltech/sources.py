from __future__ import annotations

import re
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from .ingest import normalize_space, read_pdf_text


SUPPORTED_DIRECTORY_SUFFIXES = {".txt", ".md", ".html", ".htm", ".pdf"}


@dataclass(frozen=True)
class SourceDocument:
    spec: str
    title: str
    text: str
    source_type: str


def load_source(spec: str | Path) -> SourceDocument:
    spec_text = str(spec)
    if is_url(spec_text):
        return load_url_source(spec_text)

    path = Path(spec_text)
    if path.is_dir():
        return load_directory_source(path)

    text = read_local_source_text(path)
    return SourceDocument(
        spec=spec_text,
        title=title_from_path(path),
        text=text,
        source_type=source_type_from_path(path),
    )


def is_url(spec: str) -> bool:
    return spec.startswith(("http://", "https://"))


def load_url_source(url: str) -> SourceDocument:
    request = Request(url, headers={"User-Agent": "noveltech/0.1"})
    with urlopen(request, timeout=30) as response:
        content_type = response.headers.get_content_type()
        charset = response.headers.get_content_charset() or "utf-8"
        raw = response.read()

    html = raw.decode(charset, errors="replace")
    if content_type == "text/html" or urlparse(url).path.lower().endswith((".html", ".htm")):
        parsed = parse_html_text(html)
        title = parsed.title or title_from_url(url)
        text = parsed.text
        source_type = "html-url"
    else:
        title = title_from_url(url)
        text = normalize_space(html)
        source_type = "url"

    return SourceDocument(spec=url, title=title, text=text, source_type=source_type)


def load_directory_source(path: Path) -> SourceDocument:
    if not path.exists():
        raise FileNotFoundError(path)

    documents = [
        load_source(item)
        for item in sorted(path.rglob("*"))
        if item.is_file() and item.suffix.lower() in SUPPORTED_DIRECTORY_SUFFIXES
    ]
    if not documents:
        raise ValueError(f"{path} does not contain supported source files")

    sections = [f"# {document.title}\n\n{document.text}" for document in documents]
    return SourceDocument(
        spec=str(path),
        title=title_from_path(path),
        text="\n\n".join(sections),
        source_type="directory",
    )


def read_local_source_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return read_pdf_text(path)
    if suffix in {".html", ".htm"}:
        return parse_html_text(path.read_text(encoding="utf-8")).text
    return path.read_text(encoding="utf-8")


def source_type_from_path(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return "pdf"
    if suffix in {".html", ".htm"}:
        return "html"
    return "text"


def title_from_path(path: Path) -> str:
    title = path.stem if path.suffix else path.name
    title = title.replace("-", " ").replace("_", " ")
    return " ".join(part.capitalize() for part in title.split()) or str(path)


def title_from_url(url: str) -> str:
    parsed = urlparse(url)
    name = Path(parsed.path).stem or parsed.netloc
    return title_from_path(Path(name))


@dataclass(frozen=True)
class ParsedHtml:
    title: str
    text: str


def parse_html_text(html: str) -> ParsedHtml:
    parser = ReadableHtmlParser()
    parser.feed(html)
    parser.close()
    return ParsedHtml(
        title=normalize_space(" ".join(parser.title_parts)),
        text=clean_html_text("".join(parser.text_parts)),
    )


class ReadableHtmlParser(HTMLParser):
    skip_tags = {"script", "style", "noscript", "svg", "canvas", "nav", "header", "footer", "aside"}
    block_tags = {
        "address",
        "article",
        "blockquote",
        "br",
        "dd",
        "div",
        "dl",
        "dt",
        "figcaption",
        "figure",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
        "hr",
        "li",
        "main",
        "ol",
        "p",
        "pre",
        "section",
        "table",
        "td",
        "th",
        "tr",
        "ul",
    }

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.skip_depth = 0
        self.in_pre = False
        self.in_title = False
        self.title_parts: list[str] = []
        self.text_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in self.skip_tags:
            self.skip_depth += 1
            return
        if tag == "title":
            self.in_title = True
        if tag == "pre":
            self.in_pre = True
            self.text_parts.append("\n\n```text\n")
        elif tag == "li":
            self.text_parts.append("\n- ")
        elif tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            level = int(tag[1])
            self.text_parts.append("\n\n" + ("#" * min(level, 3)) + " ")
        elif tag in self.block_tags:
            self.text_parts.append("\n\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in self.skip_tags:
            self.skip_depth = max(0, self.skip_depth - 1)
            return
        if tag == "title":
            self.in_title = False
        if tag == "pre":
            self.in_pre = False
            self.text_parts.append("\n```\n\n")
        elif tag in self.block_tags:
            self.text_parts.append("\n\n")

    def handle_data(self, data: str) -> None:
        text = data.strip()
        if not text:
            return
        if self.in_title:
            self.title_parts.append(text)
            return
        if self.skip_depth:
            return
        if self.in_pre:
            self.text_parts.append(data.rstrip("\n"))
            return
        self.text_parts.append(normalize_space(data) + " ")


def clean_html_text(text: str) -> str:
    cleaned_lines: list[str] = []
    in_code = False
    for raw_line in text.replace("\r\n", "\n").replace("\r", "\n").splitlines():
        if raw_line.strip().startswith("```"):
            line = raw_line.strip()
            if cleaned_lines and cleaned_lines[-1] != "":
                cleaned_lines.append("")
            cleaned_lines.append(line)
            in_code = not in_code
            continue

        if in_code:
            cleaned_lines.append(raw_line.rstrip())
            continue

        line = normalize_space(raw_line)
        if line:
            cleaned_lines.append(line)
        elif cleaned_lines and cleaned_lines[-1] != "":
            cleaned_lines.append("")

    while cleaned_lines and cleaned_lines[0] == "":
        cleaned_lines.pop(0)
    while cleaned_lines and cleaned_lines[-1] == "":
        cleaned_lines.pop()
    return "\n".join(cleaned_lines)
