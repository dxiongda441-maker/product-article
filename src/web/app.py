"""FastAPI application exposing the article generators."""

from __future__ import annotations

import logging
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from ..generators import WeeklyNewsGenerator
from ..utils import Scraper, StyleAdapter, SummaryEngine, WordPressDraftBuilder

logger = logging.getLogger(__name__)


class NewsItemInput(BaseModel):
    title: Optional[str] = None
    url: Optional[str] = None
    content: Optional[str] = None
    summary: Optional[str] = None


class WeeklyNewsRequest(BaseModel):
    week_label: Optional[str] = None
    items: List[NewsItemInput] = Field(default_factory=list)
    sns_links: Dict[str, str] = Field(default_factory=dict)
    auto_scrape: bool = False
    export: bool = False


class WeeklyNewsResponse(BaseModel):
    draft: Dict[str, Any]
    wordpress_payload: Optional[Dict[str, Any]] = None


def _get_project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _load_settings(project_root: Path) -> Dict:
    config_path = project_root / "config" / "settings.yaml"
    if not config_path.exists():
        logger.warning("Config file not found at %s; using defaults.", config_path)
        return {}
    try:
        return yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:  # pragma: no cover - defensive logging
        logger.error("Failed to load settings.yaml: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to load configuration")


@lru_cache(maxsize=1)
def _build_dependencies() -> Dict[str, object]:
    project_root = _get_project_root()
    settings = _load_settings(project_root)

    templates_dir = project_root / "src" / "templates"
    output_dir = project_root / "output"

    scraper = Scraper(project_root, settings)
    style_adapter = StyleAdapter(project_root)
    summary_engine = SummaryEngine()
    generator = WeeklyNewsGenerator(templates_dir, style_adapter, summary_engine)

    wp_settings = settings.get("wordpress", {})
    wp_builder = WordPressDraftBuilder(
        output_dir=output_dir,
        default_status=wp_settings.get("default_status", "draft"),
        base_url=wp_settings.get("base_url"),
        user=wp_settings.get("user"),
        application_password=wp_settings.get("application_password"),
    )

    default_sns_links = settings.get(
        "sns_links",
        {
            "X (Twitter)": "https://twitter.com/nogizaka46",
            "Instagram": "https://www.instagram.com/nogizaka46",
            "YouTube": "https://www.youtube.com/user/nogizaka46SMEJ",
        },
    )

    return {
        "generator": generator,
        "scraper": scraper,
        "style_adapter": style_adapter,
        "summary_engine": summary_engine,
        "wp_builder": wp_builder,
        "default_sns_links": default_sns_links,
    }


def create_app() -> FastAPI:
    """Return a configured FastAPI instance."""

    deps = _build_dependencies()
    static_dir = Path(__file__).resolve().parent / "static"

    app = FastAPI(title="Nogi Media System API", version="1.0.0")

    app.state.generator = deps["generator"]
    app.state.scraper = deps["scraper"]
    app.state.wp_builder = deps["wp_builder"]
    app.state.default_sns_links = deps["default_sns_links"]

    if static_dir.exists():
        app.mount("/static", StaticFiles(directory=static_dir), name="static")

    @app.get("/", response_class=HTMLResponse, tags=["Visual"])
    def root_page() -> str:
        return (static_dir / "index.html").read_text(encoding="utf-8")

    @app.get("/health", tags=["Health"])
    def health_check() -> Dict[str, str]:
        return {"status": "ok"}

    @app.post("/weekly-news", response_model=WeeklyNewsResponse, tags=["Weekly News"])
    def generate_weekly_news(request: WeeklyNewsRequest) -> WeeklyNewsResponse:
        generator: WeeklyNewsGenerator = app.state.generator
        scraper: Scraper = app.state.scraper
        wp_builder: WordPressDraftBuilder = app.state.wp_builder

        week_label = request.week_label or date.today().isoformat()
        items_payload = [item.model_dump(exclude_none=True) for item in request.items]

        if request.auto_scrape:
            logger.info("Auto-scraping news items for week %s", week_label)
            items_payload = scraper.fetch_news()

        if not items_payload:
            logger.warning("Request contained no news items; using placeholder content.")

        sns_links = request.sns_links or app.state.default_sns_links

        draft = generator.generate(
            week_label=week_label,
            items=items_payload,
            sns_links=sns_links,
        )

        payload = wp_builder.build_payload(draft)
        if request.export:
            wp_builder.export(draft, payload)

        return WeeklyNewsResponse(draft=draft, wordpress_payload=payload)

    return app


app = create_app()


if __name__ == "__main__":  # pragma: no cover - manual launch helper
    import uvicorn

    uvicorn.run("web.app:app", host="0.0.0.0", port=8000, reload=True)
