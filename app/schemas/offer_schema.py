"""Pydantic schemas for landing page and offer intelligence payloads."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from pydantic import BaseModel, Field, HttpUrl


class ScrapeTarget(BaseModel):
    """A user-provided landing page URL target."""

    brand: str
    niche: str
    url: HttpUrl
    source: str | None = None
    notes: str | None = None


class ScrapedPageData(BaseModel):
    """Raw scrape result captured by Playwright."""

    brand: str
    niche: str
    url: HttpUrl
    final_url: str | None = None
    source: str | None = None
    notes: str | None = None
    page_title: str | None = None
    meta_description: str | None = None
    html_path: Path | None = None
    screenshot_path: Path | None = None
    visible_text: str = ""
    buttons: list[str] = Field(default_factory=list)
    links: list[str] = Field(default_factory=list)
    scraped_at: datetime | None = None
    status_code: int | None = None
    error_message: str | None = None


class ExtractedOfferData(BaseModel):
    """Structured offer fields extracted from a landing page."""

    headline: str | None = None
    subheadline: str | None = None
    product_name: str | None = None
    price: str | None = None
    old_price: str | None = None
    discount: str | None = None
    cta_buttons: list[str] = Field(default_factory=list)
    bonuses: list[str] = Field(default_factory=list)
    guarantees: list[str] = Field(default_factory=list)
    pain_points: list[str] = Field(default_factory=list)
    benefits: list[str] = Field(default_factory=list)
    urgency_triggers: list[str] = Field(default_factory=list)
    scarcity_triggers: list[str] = Field(default_factory=list)
    lead_magnets: list[str] = Field(default_factory=list)
    social_proof: list[str] = Field(default_factory=list)
    page_sections: list[str] = Field(default_factory=list)
    raw_text: str = ""
    extracted_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class OfferPatternData(BaseModel):
    """Aggregated pattern row prepared for storage and reports."""

    niche: str
    pattern_type: str
    pattern_value: str
    frequency: int
    example_urls: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
