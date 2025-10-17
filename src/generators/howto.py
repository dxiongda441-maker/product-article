"""
How-to article generator providing fan tips and configurations.
"""

from __future__ import annotations

import logging
from pathlib import Path
from string import Template
from typing import Dict, List

from slugify import slugify

logger = logging.getLogger(__name__)


class HowToGenerator:
    """Provide scenario-based advice for fans."""

    template_name = "howto.md"

    def __init__(self, templates_dir: Path, style_adapter) -> None:
        self.templates_dir = templates_dir
        self.style_adapter = style_adapter

    def generate(
        self,
        scenario: str,
        tips: List[str],
        recommended_goods: List[Dict[str, str]],
        sns_links: Dict[str, str],
    ) -> Dict[str, str]:
        """
        Args:
            scenario: シチュエーション名。
            tips: ファン向けのアドバイス。
            recommended_goods: 推奨グッズ情報。
            sns_links: SNS導線。
        """
        logger.info("Generating how-to article for scenario '%s'", scenario)
        template = Template(
            (self.templates_dir / self.template_name).read_text(encoding="utf-8")
        )

        tips_formatted = "\n".join(f"- {tip}" for tip in tips)
        goods_formatted = "\n".join(
            f"- {item.get('name', '不明')}: {item.get('reason', '理由を入力してください')}（{item.get('url', '#')}）"
            for item in recommended_goods
        )

        body = template.safe_substitute(
            scenario=scenario,
            tips=tips_formatted,
            goods=goods_formatted,
            sns_links="\n".join(
                f"- [{name}]({url})" for name, url in sns_links.items()
            ),
        )
        styled = self.style_adapter.apply_style(body, persona="Nogi Navi")
        slug = slugify(f"howto-{scenario}")
        return {
            "title": f"{scenario}を極める乃木坂46ファンの心得",
            "slug": slug,
            "category": "HowTo",
            "tags": ["乃木坂46", "ノウハウ", scenario],
            "markdown": styled,
        }
