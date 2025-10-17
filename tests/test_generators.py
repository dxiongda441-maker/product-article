import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(PROJECT_ROOT / "src"))

from generators import WeeklyNewsGenerator  # noqa: E402
from utils import StyleAdapter, SummaryEngine  # noqa: E402


@pytest.fixture
def templates_dir() -> Path:
    return PROJECT_ROOT / "src" / "templates"


def test_weekly_news_generator_outputs_required_fields(tmp_path, templates_dir):
    adapter = StyleAdapter(PROJECT_ROOT)
    summary_engine = SummaryEngine()
    generator = WeeklyNewsGenerator(templates_dir, adapter, summary_engine)
    draft = generator.generate(
        week_label="2025-10-15",
        items=[
            {
                "title": "テストニュース",
                "url": "https://example.com",
                "content": "これはテスト記事です。新しい要約ロジックが意図通りに動作します。",
            }
        ],
        sns_links={"Twitter": "https://example.com"},
    )
    assert draft["category"] == "News"
    assert draft["title"].startswith("乃木坂46週刊ニュースまとめ")
    assert draft["markdown"].strip().startswith("# 乃木坂46週刊ニュースまとめ")
