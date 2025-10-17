"""
Simple summarisation utilities for scraped articles.
"""

from __future__ import annotations

import logging
from typing import Dict, List

import numpy as np

logger = logging.getLogger(__name__)


class SummaryEngine:
    """Provide lightweight summarisation capabilities."""

    def summarise_articles(self, articles: List[Dict[str, str]]) -> List[str]:
        """
        Compress articles to one-sentence highlights.

        Args:
            articles: スクレイピング済みの記事テキスト。

        Returns:
            記事ごとの要約リスト。
        """
        summaries: List[str] = []
        for article in articles:
            text = article.get("content") or article.get("summary") or ""
            if not text:
                summaries.append("詳細は公式サイトをチェックしよう。")
                continue
            sentences = [s.strip() for s in text.split("。") if s.strip()]
            if not sentences:
                summaries.append(text[:60] + "…")
                continue
            lengths = np.argsort([-len(s) for s in sentences])
            top_sentence = sentences[lengths[0]]
            summaries.append(f"{top_sentence}。")
        logger.info("Summarised %d articles", len(summaries))
        return summaries
