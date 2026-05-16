"""Repository helpers used by CLI and dashboard layers."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.orm import Session, joinedload

from app.database.models import ExtractedOffer, LandingPage, OfferPattern
from app.schemas.offer_schema import ExtractedOfferData, OfferPatternData, ScrapedPageData


JSON_FIELDS = {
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
}


def to_json(value: Any) -> str:
    """Serialize a value for SQLite text storage."""

    return json.dumps(value or [], ensure_ascii=False)


def from_json(value: str | None) -> list[Any]:
    """Parse a JSON list stored in SQLite text columns."""

    if not value:
        return []
    try:
        parsed = json.loads(value)
        return parsed if isinstance(parsed, list) else [parsed]
    except json.JSONDecodeError:
        return [value]


class LandingPageRepository:
    """CRUD helpers for landing pages."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def upsert_target(
        self,
        *,
        brand: str,
        niche: str,
        url: str,
        source: str | None = None,
        notes: str | None = None,
    ) -> LandingPage:
        """Insert or update a URL target before scraping."""

        page = self.session.scalar(select(LandingPage).where(LandingPage.url == url))
        if page is None:
            page = LandingPage(brand=brand, niche=niche, url=url)
            self.session.add(page)
        page.brand = brand
        page.niche = niche
        page.source = source
        page.notes = notes
        return page

    def save_scraped_page(self, scraped: ScrapedPageData) -> LandingPage:
        """Persist scrape output and return the landing page row."""

        page = self.upsert_target(
            brand=scraped.brand,
            niche=scraped.niche,
            url=str(scraped.url),
            source=scraped.source,
            notes=scraped.notes,
        )
        page.final_url = str(scraped.final_url) if scraped.final_url else None
        page.page_title = scraped.page_title
        page.meta_description = scraped.meta_description
        page.screenshot_path = str(scraped.screenshot_path) if scraped.screenshot_path else None
        page.html_path = str(scraped.html_path) if scraped.html_path else None
        page.scraped_at = scraped.scraped_at
        page.status_code = scraped.status_code
        page.error_message = scraped.error_message
        return page

    def list_all(self) -> list[LandingPage]:
        """Return all landing pages with offers preloaded."""

        return list(
            self.session.scalars(
                select(LandingPage)
                .options(joinedload(LandingPage.extracted_offer))
                .order_by(LandingPage.niche, LandingPage.brand)
            )
        )

    def get_pages_for_extraction(self) -> list[LandingPage]:
        """Return pages that have raw HTML or raw sample text to extract from."""

        return list(
            self.session.scalars(
                select(LandingPage)
                .options(joinedload(LandingPage.extracted_offer))
                .order_by(LandingPage.id)
            )
        )


class OfferRepository:
    """Persistence and dashboard projection helpers for extracted offers."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def upsert(self, landing_page_id: int, offer: ExtractedOfferData) -> ExtractedOffer:
        """Insert or replace extracted offer data for a landing page."""

        row = self.session.scalar(
            select(ExtractedOffer).where(ExtractedOffer.landing_page_id == landing_page_id)
        )
        if row is None:
            row = ExtractedOffer(landing_page_id=landing_page_id)
            self.session.add(row)

        for field_name, field_value in offer.model_dump().items():
            if field_name in {"landing_page_id"}:
                continue
            if field_name in JSON_FIELDS:
                setattr(row, field_name, to_json(field_value))
            else:
                setattr(row, field_name, field_value)
        row.extracted_at = offer.extracted_at or datetime.now(UTC)
        return row

    def list_joined_records(self) -> list[dict[str, Any]]:
        """Return denormalized landing page and offer records for analysis/export."""

        pages = LandingPageRepository(self.session).list_all()
        records: list[dict[str, Any]] = []
        for page in pages:
            offer = page.extracted_offer
            row: dict[str, Any] = {
                "landing_page_id": page.id,
                "brand": page.brand,
                "niche": page.niche,
                "url": page.url,
                "final_url": page.final_url,
                "source": page.source,
                "notes": page.notes,
                "page_title": page.page_title,
                "meta_description": page.meta_description,
                "screenshot_path": page.screenshot_path,
                "html_path": page.html_path,
                "scraped_at": page.scraped_at,
                "status_code": page.status_code,
                "error_message": page.error_message,
            }
            if offer is not None:
                for column in [
                    "headline",
                    "subheadline",
                    "product_name",
                    "price",
                    "old_price",
                    "discount",
                    "raw_text",
                    "extracted_at",
                ]:
                    row[column] = getattr(offer, column)
                for column in JSON_FIELDS:
                    row[column] = from_json(getattr(offer, column))
            else:
                row.update(
                    {
                        "headline": None,
                        "subheadline": None,
                        "product_name": None,
                        "price": None,
                        "old_price": None,
                        "discount": None,
                        "raw_text": None,
                        "extracted_at": None,
                    }
                )
                for column in JSON_FIELDS:
                    row[column] = []
            records.append(row)
        return records


class PatternRepository:
    """Persistence helpers for aggregated offer patterns."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def replace_all(self, patterns: list[OfferPatternData]) -> None:
        """Replace stored pattern rows with a fresh analysis result."""

        self.session.execute(delete(OfferPattern))
        for pattern in patterns:
            self.session.add(
                OfferPattern(
                    niche=pattern.niche,
                    pattern_type=pattern.pattern_type,
                    pattern_value=pattern.pattern_value,
                    frequency=pattern.frequency,
                    example_urls=to_json(pattern.example_urls),
                    created_at=pattern.created_at,
                )
            )

    def list_all(self) -> list[dict[str, Any]]:
        """Return pattern rows for reports and dashboards."""

        rows = list(self.session.scalars(select(OfferPattern).order_by(OfferPattern.pattern_type)))
        return [
            {
                "id": row.id,
                "niche": row.niche,
                "pattern_type": row.pattern_type,
                "pattern_value": row.pattern_value,
                "frequency": row.frequency,
                "example_urls": from_json(row.example_urls),
                "created_at": row.created_at,
            }
            for row in rows
        ]


def read_text_file(path: str | Path | None) -> str:
    """Read a UTF-8 text file if it exists."""

    if not path:
        return ""
    file_path = Path(path)
    if not file_path.exists():
        return ""
    return file_path.read_text(encoding="utf-8", errors="ignore")
