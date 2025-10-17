"""
NLP utilities for style adaptation using past drafts.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict

logger = logging.getLogger(__name__)


class StyleAdapter:
    """
    Apply lightweight style adjustments to generated text.

    NOTE: プロトタイプでは spaCy や transformers の fine-tuning ではなく、
    文字列後処理によってスタイルを整えている。
    """

    def __init__(self, project_root: Path) -> None:
        self.project_root = project_root
        self.training_dir = self.project_root / "data" / "training_corpus"

    def apply_style(self, text: str, persona: str = "Nogi Navi") -> str:
        """
        Inject persona signature and adjust tone.
        """
        if not text:
            return text

        styled = text.strip()
        signature = (
            "\n\n---\n"
            f"この記事は乃木坂46公式ガイド「{persona}」がお届けしました。"
        )
        if not styled.endswith(signature):
            styled += signature
        return styled

    def training_summary(self) -> Dict[str, int]:
        """
        Inspect training corpus directory to report available files.
        """
        if not self.training_dir.exists():
            logger.warning("Training corpus directory missing at %s", self.training_dir)
            return {"files": 0}

        count = len(list(self.training_dir.glob("*.md")))
        logger.info("Detected %d training files for style adaptation", count)
        return {"files": count}
