"""
Merchandise spotlight generator highlighting Nogizaka46 goods.
"""

from __future__ import annotations

import logging
from pathlib import Path
from string import Template
from typing import Dict, List

from slugify import slugify

logger = logging.getLogger(__name__)


class MerchandiseGenerator:
    """Create product-focused articles to promote official goods."""

    template_name = "merchandise.md"

    def __init__(self, templates_dir: Path, style_adapter) -> None:
        self.templates_dir = templates_dir
        self.style_adapter = style_adapter

    def generate(
        self,
        lineup: List[Dict[str, str]],
        sns_links: Dict[str, str],
    ) -> Dict[str, str]:
        """
        Args:
            lineup: 商品情報のリスト。name, feature, price, urlが含まれる想定。
            sns_links: SNS導線。
        """
        logger.info("Generating merchandise feature for %d items", len(lineup))
        template = Template(
            (self.templates_dir / self.template_name).read_text(encoding="utf-8")
        )

        product_lines = []
        for product in lineup:
            product_lines.append(
                f"### {product.get('name', '商品名未設定')}\n"
                f"- 推しポイント: {product.get('feature', '魅力を入力してください')}\n"
                f"- 価格: {product.get('price', '不明')}\n"
                f"- 購入リンク: {product.get('url', '#')}\n"
            )

        body = template.safe_substitute(
            products="\n".join(product_lines),
            sns_links="\n".join(
                f"- [{name}]({url})" for name, url in sns_links.items()
            ),
        )
        styled = self.style_adapter.apply_style(body, persona="Nogi Navi")
        slug = slugify("nogi-merch-lineup")

        return {
            "title": "乃木坂46最新グッズまとめ",
            "slug": slug,
            "category": "Merch",
            "tags": ["乃木坂46", "グッズ"],
            "markdown": styled,
        }
