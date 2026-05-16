"""Application configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


def _env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


@dataclass(frozen=True)
class Settings:
    """Runtime settings for scraping, storage, extraction, and exports."""

    project_root: Path = PROJECT_ROOT
    data_dir: Path = PROJECT_ROOT / "data"
    input_dir: Path = PROJECT_ROOT / "data" / "input"
    raw_html_dir: Path = PROJECT_ROOT / "data" / "raw_html"
    screenshot_dir: Path = PROJECT_ROOT / "data" / "screenshots"
    export_dir: Path = PROJECT_ROOT / "data" / "exports"
    sample_dir: Path = PROJECT_ROOT / "data" / "sample"
    database_path: Path = PROJECT_ROOT / "data" / "ad_landing_intelligence.db"
    browser_timeout_ms: int = int(os.getenv("BROWSER_TIMEOUT_MS", "30000"))
    page_load_wait_ms: int = int(os.getenv("PAGE_LOAD_WAIT_MS", "2000"))
    scrape_retries: int = int(os.getenv("SCRAPE_RETRIES", "2"))
    rate_limit_seconds: float = float(os.getenv("RATE_LIMIT_SECONDS", "2.0"))
    respect_robots_txt: bool = _env_bool("RESPECT_ROBOTS_TXT", True)
    headless: bool = _env_bool("HEADLESS", True)
    user_agent: str = os.getenv(
        "USER_AGENT",
        "AdLandingIntelligenceBot/0.1 (+portfolio project; public landing pages only)",
    )
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    @property
    def database_url(self) -> str:
        """Return a SQLAlchemy-compatible database URL."""

        return os.getenv("DATABASE_URL", f"sqlite:///{self.database_path.as_posix()}")

    def ensure_directories(self) -> None:
        """Create all runtime data directories."""

        for path in [
            self.data_dir,
            self.input_dir,
            self.raw_html_dir,
            self.screenshot_dir,
            self.export_dir,
            self.sample_dir,
        ]:
            path.mkdir(parents=True, exist_ok=True)


settings = Settings()
