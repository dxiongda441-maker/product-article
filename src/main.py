"""
CLI entry point for generating Nogizaka46 owned media articles.
"""

from __future__ import annotations

import argparse
import logging
import os
from datetime import date
from pathlib import Path
from typing import Dict

import yaml

from generators import (
    ColumnGenerator,
    HowToGenerator,
    MerchandiseGenerator,
    WeeklyNewsGenerator,
)
from utils import Scraper, StyleAdapter, SummaryEngine, WordPressDraftBuilder

logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(name)s:%(message)s")
logger = logging.getLogger(__name__)


def load_settings(config_path: Path) -> Dict:
    if not config_path.exists():
        logger.warning("Config file not found at %s; using defaults.", config_path)
        return {}
    return yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}


def get_project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Nogi Media System generator")
    parser.add_argument(
        "--type",
        required=True,
        choices=["weekly_news", "column", "merchandise", "howto"],
        help="生成する記事タイプ",
    )
    parser.add_argument("--week", help="週刊ニュース用の週ラベル (例: 2024-05-01)")
    parser.add_argument("--topic", help="コラムのテーマ")
    parser.add_argument("--angle", help="コラムの切り口")
    parser.add_argument("--scenario", help="HowTo 記事のシナリオ")
    return parser


def main() -> None:
    args = build_arg_parser().parse_args()
    project_root = get_project_root()
    settings = load_settings(project_root / "config" / "settings.yaml")

    templates_dir = project_root / "src" / "templates"
    output_dir = project_root / "output"

    scraper = Scraper(project_root, settings)
    style_adapter = StyleAdapter(project_root)
    summary_engine = SummaryEngine()
    wp_settings = settings.get("wordpress", {})
    wp_builder = WordPressDraftBuilder(
        output_dir=output_dir,
        default_status=wp_settings.get("default_status", "draft"),
        base_url=os.getenv("WORDPRESS_BASE_URL", wp_settings.get("base_url")),
        user=os.getenv("WORDPRESS_USER", wp_settings.get("user")),
        application_password=os.getenv(
            "WORDPRESS_APP_PASSWORD", wp_settings.get("application_password")
        ),
    )
    logger.info("WordPress settings summary: %s", wp_builder.settings_summary())

    sns_links = settings.get(
        "sns_links",
        {
            "X (Twitter)": "https://twitter.com/nogizaka46",
            "Instagram": "https://www.instagram.com/nogizaka46",
            "YouTube": "https://www.youtube.com/user/nogizaka46SMEJ",
        },
    )

    if args.type == "weekly_news":
        week_label = args.week or date.today().isoformat()
        news_items = scraper.fetch_news()
        generator = WeeklyNewsGenerator(templates_dir, style_adapter, summary_engine)
        draft = generator.generate(week_label=week_label, items=news_items, sns_links=sns_links)
    elif args.type == "column":
        topic = args.topic or "乃木坂46を支える舞台裏ストーリー"
        angle = args.angle or "ファン目線で読み解く4つの注目ポイント"
        insights = {
            "background": "乃木坂46の活動背景と最新トレンドを整理しました。",
            "unique_view": "Nogi Navi 独自の取材から得た視点を交えて解説します。",
            "summary": "読後に持ち帰れる示唆とメッセージをまとめました。",
        }
        generator = ColumnGenerator(templates_dir, style_adapter)
        draft = generator.generate(topic=topic, angle=angle, insights=insights, sns_links=sns_links)
    elif args.type == "merchandise":
        lineup = scraper.fetch_merchandise()
        generator = MerchandiseGenerator(templates_dir, style_adapter)
        draft = generator.generate(lineup=lineup, sns_links=sns_links)
    else:
        scenario = args.scenario or "ライブ参戦を120%楽しむための準備術"
        tips = [
            "開演前に最新セットリストをチェックして予習する",
            "会場ルールとSNSでのマナーを事前に確認しておく",
            "推しメンカラーのグッズで一体感を演出する",
        ]
        goods = [
            {
                "name": "双眼鏡",
                "reason": "遠目でもメンバーの表情をしっかり追える必需品",
                "url": "https://example.com/goods/binoculars",
            },
            {
                "name": "モバイルバッテリー",
                "reason": "待機時間のSNS更新や電子チケット管理に便利",
                "url": "https://example.com/goods/battery",
            },
        ]
        generator = HowToGenerator(templates_dir, style_adapter)
        draft = generator.generate(
            scenario=scenario,
            tips=tips,
            recommended_goods=goods,
            sns_links=sns_links,
        )

    payload = wp_builder.build_payload(draft)
    wp_builder.export(draft, payload)


if __name__ == "__main__":
    main()
