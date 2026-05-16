"""Screenshot and snapshot file naming helpers."""

from __future__ import annotations

import re
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlparse


SLUG_RE = re.compile(r"[^a-zA-Z0-9_-]+")


def safe_slug(value: str, *, max_length: int = 80) -> str:
    """Return a filesystem-safe slug for URLs and brands."""

    value = value.strip().lower()
    value = SLUG_RE.sub("-", value).strip("-")
    return value[:max_length] or "landing-page"


def build_snapshot_paths(
    *,
    brand: str,
    url: str,
    html_dir: Path,
    screenshot_dir: Path,
    timestamp: datetime | None = None,
) -> tuple[Path, Path]:
    """Build deterministic HTML and screenshot paths for a scrape target."""

    timestamp = timestamp or datetime.now(UTC)
    parsed = urlparse(url)
    slug = safe_slug(f"{brand}-{parsed.netloc}-{parsed.path}")
    suffix = timestamp.strftime("%Y%m%d%H%M%S")
    return html_dir / f"{slug}-{suffix}.html", screenshot_dir / f"{slug}-{suffix}.png"
