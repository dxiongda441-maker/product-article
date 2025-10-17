"""Compatibility wrappers for importing the src.web package."""

from src.web.app import app, create_app  # noqa: F401

__all__ = ["app", "create_app"]

