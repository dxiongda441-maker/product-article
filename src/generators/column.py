"""
Opinion column generator focused on Nogizaka46 related themes.
"""

from __future__ import annotations

import logging
from pathlib import Path
from string import Template
from typing import Dict

from slugify import slugify

logger = logging.getLogger(__name__)


class ColumnGenerator:
    """Generate opinion pieces with custom style and CTA."""

    template_name = "column.md"

    def __init__(self, templates_dir: Path, style_adapter) -> None:
        self.templates_dir = templates_dir
        self.style_adapter = style_adapter

    def generate(
        self,
        topic: str,
        angle: str,
        insights: Dict[str, str],
        sns_links: Dict[str, str],
    ) -> Dict[str, str]:
        """
        Produce a column article using the column template.

        Args:
            topic: コラムのテーマ。
            angle: 独自視点の要約。
            insights: 背景や主張などのキーポイント。
            sns_links: SNS導線。

        Returns:
            Draft metadataとMarkdown本文を含む辞書。
        """
        logger.info("Generating column for topic '%s'", topic)
        template = Template(
            (self.templates_dir / self.template_name).read_text(encoding="utf-8")
        )
        body = template.safe_substitute(
            topic=topic,
            hook=angle,
            background=insights.get("background", ""),
            unique_view=insights.get("unique_view", ""),
            summary=insights.get("summary", ""),
            sns_links="\n".join(
                f"- [{name}]({url})" for name, url in sns_links.items()
            ),
        )
        styled = self.style_adapter.apply_style(body, persona="Nogi Navi")
        slug = slugify(f"column-{topic}")
        return {
            "title": f"{topic}｜Nogi Naviコラム",
            "slug": slug,
            "category": "Column",
            "tags": ["乃木坂46", "コラム", topic],
            "markdown": styled,
        }
