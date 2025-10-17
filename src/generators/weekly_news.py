"""
Weekly news generator for Nogizaka46 related updates.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from string import Template
from typing import Dict, List

from slugify import slugify

logger = logging.getLogger(__name__)


@dataclass
class NewsItem:
    """Represents a single news topic sourced from scraping results."""

    title: str
    url: str
    summary: str


class WeeklyNewsGenerator:
    """Create weekly news digests with summaries and SNS call-to-actions."""

    template_name = "weekly_news.md"

    def __init__(self, templates_dir: Path, style_adapter, summary_engine) -> None:
        self.templates_dir = templates_dir
        self.style_adapter = style_adapter
        self.summary_engine = summary_engine

    def generate(
        self,
        week_label: str,
        items: List[Dict[str, str]],
        sns_links: Dict[str, str],
    ) -> Dict[str, str]:
        """
        Build the weekly news article content.

        Args:
            week_label: ISO形式などで指定する週ラベル。
            items: ニュース記事の辞書データ。
            sns_links: SNSへの誘導リンク。

        Returns:
            Draft metadata と Markdown 本文を含む辞書。
        """
        logger.info("Generating weekly news digest for %s", week_label)
        news_items = self._prepare_items(items)
        body = self._render_template(week_label, news_items, sns_links)

        title = f"乃木坂46週刊ニュースまとめ {week_label}"
        content = self.style_adapter.apply_style(body, persona="Nogi Navi")
        slug = slugify(f"nogi-weekly-{week_label}")

        return {
            "title": title,
            "slug": slug,
            "category": "News",
            "tags": ["乃木坂46", "ニュース", "週刊まとめ"],
            "markdown": content,
        }

    def _prepare_items(self, items: List[Dict[str, str]]) -> List[NewsItem]:
        if not items:
            logger.warning("No news items supplied; using placeholder content.")
            items = [
                {
                    "title": "サンプルニュース",
                    "url": "https://example.com/nogizaka46/sample",
                    "content": "乃木坂46に関する最新情報が準備中です。",
                }
            ]

        summaries = self.summary_engine.summarise_articles(items)
        prepared = []
        for raw, summary in zip(items, summaries):
            prepared.append(
                NewsItem(
                    title=raw.get("title", "タイトル未設定"),
                    url=raw.get("url", "#"),
                    summary=summary,
                )
            )
        return prepared

    def _render_template(
        self, week_label: str, items: List[NewsItem], sns_links: Dict[str, str]
    ) -> str:
        template_path = self.templates_dir / self.template_name
        content = template_path.read_text(encoding="utf-8")
        template = Template(content)

        news_blocks = []
        for idx, item in enumerate(items, start=1):
            news_blocks.append(
                f"### トピック{idx}: {item.title}\n"
                f"- サマリー: {item.summary}\n"
                f"- 参照リンク: {item.url}\n"
            )
        news_section = "\n".join(news_blocks)

        return template.safe_substitute(
            week_label=week_label,
            news_section=news_section,
            sns_links="\n".join(
                f"- [{name}]({url})" for name, url in sns_links.items()
            ),
        )
