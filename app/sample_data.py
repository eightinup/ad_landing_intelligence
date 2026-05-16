"""Sample portfolio dataset loader."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
from loguru import logger

from app.config import settings
from app.database.repositories import LandingPageRepository, OfferRepository
from app.database.session import SessionLocal, init_db
from app.schemas.offer_schema import ExtractedOfferData, ScrapedPageData


LIST_COLUMNS = [
    "cta_buttons",
    "bonuses",
    "guarantees",
    "pain_points",
    "benefits",
    "urgency_triggers",
    "scarcity_triggers",
    "lead_magnets",
    "social_proof",
    "page_sections",
]


def parse_list(value: object) -> list[str]:
    """Parse pipe-separated demo list fields."""

    if value is None or (isinstance(value, float) and pd.isna(value)):
        return []
    return [item.strip() for item in str(value).split("|") if item.strip()]


def load_sample_data(sample_csv: str | Path | None = None) -> int:
    """Load realistic demo landing pages and offers into SQLite."""

    settings.ensure_directories()
    init_db()
    csv_path = Path(sample_csv or settings.sample_dir / "demo_landing_pages.csv")
    if not csv_path.exists():
        raise FileNotFoundError(f"Sample data file not found: {csv_path}")

    frame = pd.read_csv(csv_path).fillna("")
    count = 0
    with SessionLocal() as session:
        page_repo = LandingPageRepository(session)
        offer_repo = OfferRepository(session)
        for row in frame.to_dict(orient="records"):
            page = page_repo.save_scraped_page(
                ScrapedPageData(
                    brand=str(row["brand"]),
                    niche=str(row["niche"]),
                    url=str(row["url"]),
                    final_url=str(row["url"]),
                    source=str(row.get("source") or "demo"),
                    notes=str(row.get("notes") or "Sample portfolio row"),
                    page_title=str(row.get("page_title") or row.get("headline") or ""),
                    meta_description=str(row.get("meta_description") or ""),
                    html_path=settings.project_root / str(row.get("html_path") or ""),
                    screenshot_path=settings.project_root / str(row.get("screenshot_path") or ""),
                    scraped_at=datetime.now(UTC),
                    status_code=200,
                )
            )
            offer = ExtractedOfferData(
                headline=str(row.get("headline") or "") or None,
                subheadline=str(row.get("subheadline") or "") or None,
                product_name=str(row.get("product_name") or "") or None,
                price=str(row.get("price") or "") or None,
                old_price=str(row.get("old_price") or "") or None,
                discount=str(row.get("discount") or "") or None,
                cta_buttons=parse_list(row.get("cta_buttons")),
                bonuses=parse_list(row.get("bonuses")),
                guarantees=parse_list(row.get("guarantees")),
                pain_points=parse_list(row.get("pain_points")),
                benefits=parse_list(row.get("benefits")),
                urgency_triggers=parse_list(row.get("urgency_triggers")),
                scarcity_triggers=parse_list(row.get("scarcity_triggers")),
                lead_magnets=parse_list(row.get("lead_magnets")),
                social_proof=parse_list(row.get("social_proof")),
                page_sections=parse_list(row.get("page_sections")),
                raw_text=str(row.get("raw_text") or ""),
            )
            session.flush()
            offer_repo.upsert(page.id, offer)
            count += 1
        session.commit()
    logger.info("Loaded {} demo landing pages into {}", count, settings.database_path)
    return count
