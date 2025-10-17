"""
Convert generated drafts into WordPress REST API payloads.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Dict

logger = logging.getLogger(__name__)


class WordPressDraftBuilder:
    """Prepare WordPress-ready payloads and export them to disk."""

    def __init__(
        self,
        output_dir: Path,
        default_status: str = "draft",
        base_url: str | None = None,
        user: str | None = None,
        application_password: str | None = None,
    ) -> None:
        self.output_dir = output_dir
        self.default_status = default_status
        self.base_url = base_url
        self.user = user
        self.application_password = application_password

    def build_payload(self, draft: Dict[str, str]) -> Dict[str, str]:
        """
        Convert the in-memory draft to a WordPress REST payload.
        """
        content = draft.get("markdown", "")
        block_content = self._markdown_to_blocks(content)
        payload = {
            "title": draft.get("title", "タイトル未設定"),
            "slug": draft.get("slug", "nogi-draft"),
            "status": self.default_status,
            "author": "Nogi Navi",
            "categories": [draft.get("category", "News")],
            "tags": draft.get("tags", []),
            "content": block_content,
        }
        logger.info("Prepared WordPress payload for '%s'", payload["title"])
        return payload

    def settings_summary(self) -> Dict[str, str | None]:
        """Expose credential settings without leaking sensitive values."""
        return {
            "base_url": self.base_url,
            "user": self.user,
            "status": self.default_status,
            "has_application_password": bool(self.application_password),
        }

    def export(self, draft: Dict[str, str], payload: Dict[str, str]) -> None:
        """
        Write markdown and JSON payload to the output directory.
        """
        drafts_dir = self.output_dir / "drafts"
        drafts_dir.mkdir(parents=True, exist_ok=True)
        slug = payload["slug"]
        markdown_path = drafts_dir / f"{slug}.md"
        json_path = drafts_dir / f"{slug}.json"
        markdown_path.write_text(draft.get("markdown", ""), encoding="utf-8")
        json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        logger.info("Draft exported to %s and %s", markdown_path, json_path)

    def _markdown_to_blocks(self, markdown_text: str) -> str:
        """
        Convert Markdown paragraphs to simple WordPress block syntax.
        """
        paragraphs = [p.strip() for p in markdown_text.split("\n\n") if p.strip()]
        blocks = []
        for paragraph in paragraphs:
            blocks.append("<!-- wp:paragraph -->")
            blocks.append(paragraph)
            blocks.append("<!-- /wp:paragraph -->")
        return "\n".join(blocks)
