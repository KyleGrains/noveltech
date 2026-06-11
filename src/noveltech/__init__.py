"""Fuse two sources into paired reading sessions."""

from .reader import create_fusion_plan, create_fusion_plan_from_paths, create_fusion_plan_from_sources
from .html_render import render_reading_plan_html
from .read_render import render_reading_plan_markdown

__all__ = [
    "__version__",
    "create_fusion_plan",
    "create_fusion_plan_from_paths",
    "create_fusion_plan_from_sources",
    "render_reading_plan_html",
    "render_reading_plan_markdown",
]

__version__ = "0.1.0"
