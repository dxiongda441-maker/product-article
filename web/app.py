"""Expose the FastAPI app under the top-level package namespace."""

from __future__ import annotations

from src.web.app import app, create_app  # noqa: F401

__all__ = ["app", "create_app"]


if __name__ == "__main__":  # pragma: no cover - manual launch helper
    import uvicorn

    uvicorn.run("web.app:app", host="0.0.0.0", port=8000, reload=True)
