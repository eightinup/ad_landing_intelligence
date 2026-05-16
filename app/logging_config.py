"""Logging setup for CLI, scraper, and analysis workflows."""

from __future__ import annotations

import sys

from loguru import logger

from app.config import settings


def configure_logging(level: str | None = None) -> None:
    """Configure a compact Loguru sink for local portfolio workflows."""

    logger.remove()
    logger.add(
        sys.stderr,
        level=level or settings.log_level,
        colorize=True,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | {message}",
    )


__all__ = ["configure_logging", "logger"]
