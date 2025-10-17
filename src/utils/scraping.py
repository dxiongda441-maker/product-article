"""
Scraping utility to ingest Nogizaka46 related content sources.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Dict, List

import requests
from bs4 import BeautifulSoup

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}
logger = logging.getLogger(__name__)


class Scraper:
    """Fetch raw data from configured sources; falls back to local samples."""

    def __init__(self, project_root: Path, settings: Dict) -> None:
        self.project_root = project_root
        self.settings = settings

    def fetch_news(self, save: bool = True) -> List[Dict[str, str]]:
        """
        Retrieve news articles from configured sources, falling back to samples.
        """
        entries: List[Dict[str, str]] = []
        sources = self.settings.get("scraping", {}).get("sources", [])

        for source in sources:
            url = source.get("url")
            selector = source.get("selector")
            if not url or not selector:
                continue
            try:
                logger.info("Fetching %s", url)
                response = requests.get(url, timeout=10, headers=DEFAULT_HEADERS)
                response.raise_for_status()
            except requests.RequestException as exc:
                logger.error("Failed to fetch %s: %s", url, exc)
                continue

            soup = BeautifulSoup(response.text, "html.parser")
            elements = soup.select(selector)
            if not elements:
                logger.warning("No elements found for selector %s at %s", selector, url)
                continue

            for element in elements[:5]:
                title = element.get_text(strip=True)
                link = element.find("a")
                href = link["href"] if link and link.has_attr("href") else url
                summary = element.get_text(" ", strip=True)
                entries.append(
                    {
                        "title": title or "タイトル未設定",
                        "url": href,
                        "content": summary,
                        "source": source.get("name", "unknown"),
                    }
                )

        if not entries:
            logger.warning("Using local sample data due to fetch failure.")
            return self._load_sample()

        if save:
            raw_path = self.project_root / "data" / "raw" / "fetched_news.json"
            raw_path.write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8")
            logger.info("Saved fetched news to %s", raw_path)
        return entries

    def fetch_merchandise(self) -> List[Dict[str, str]]:
        """
        Return merchandise data, augmented by config file where available.
        """
        config_items = self.settings.get("merchandise", {}).get("items", [])
        if config_items:
            logger.info("Loaded %d merchandise entries from settings", len(config_items))
            return config_items

        logger.info("Using fallback merchandise samples.")
        return [
            {
                "name": "乃木坂46 ライブツアーTシャツ",
                "feature": "最新ツアーロゴと軽量素材で夏場も快適。",
                "price": "¥3,200",
                "url": "https://example.com/goods/tshirt",
            },
            {
                "name": "推しメンマフラータオル",
                "feature": "推しカラーを強調できる定番アイテム。",
                "price": "¥2,000",
                "url": "https://example.com/goods/towel",
            },
        ]

    def _load_sample(self) -> List[Dict[str, str]]:
        raw_dir = self.project_root / "data" / "raw"
        collected_path = raw_dir / "collected_news.json"
        if collected_path.exists():
            logger.info("Loading collected news data from %s", collected_path)
            return json.loads(collected_path.read_text(encoding="utf-8"))

        sample_path = raw_dir / "sample_news.json"
        if not sample_path.exists():
            logger.error("Sample news file missing at %s", sample_path)
            return []

        logger.info("Loading sample news data from %s", sample_path)
        with sample_path.open(encoding="utf-8") as fh:
            return json.load(fh)
