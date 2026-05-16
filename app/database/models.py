"""SQLAlchemy models for landing page intelligence data."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class for all ORM models."""


class LandingPage(Base):
    """Raw scrape metadata for a public landing page."""

    __tablename__ = "landing_pages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    brand: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    niche: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    url: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    final_url: Mapped[str | None] = mapped_column(Text)
    source: Mapped[str | None] = mapped_column(String(255))
    notes: Mapped[str | None] = mapped_column(Text)
    page_title: Mapped[str | None] = mapped_column(Text)
    meta_description: Mapped[str | None] = mapped_column(Text)
    screenshot_path: Mapped[str | None] = mapped_column(Text)
    html_path: Mapped[str | None] = mapped_column(Text)
    scraped_at: Mapped[datetime | None] = mapped_column(DateTime)
    status_code: Mapped[int | None] = mapped_column(Integer)
    error_message: Mapped[str | None] = mapped_column(Text)

    extracted_offer: Mapped["ExtractedOffer"] = relationship(
        back_populates="landing_page",
        cascade="all, delete-orphan",
        uselist=False,
    )


class ExtractedOffer(Base):
    """Structured offer intelligence extracted from raw HTML and text."""

    __tablename__ = "extracted_offers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    landing_page_id: Mapped[int] = mapped_column(
        ForeignKey("landing_pages.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    headline: Mapped[str | None] = mapped_column(Text)
    subheadline: Mapped[str | None] = mapped_column(Text)
    product_name: Mapped[str | None] = mapped_column(Text)
    price: Mapped[str | None] = mapped_column(String(100))
    old_price: Mapped[str | None] = mapped_column(String(100))
    discount: Mapped[str | None] = mapped_column(String(100))
    cta_buttons: Mapped[str | None] = mapped_column(Text)
    bonuses: Mapped[str | None] = mapped_column(Text)
    guarantees: Mapped[str | None] = mapped_column(Text)
    pain_points: Mapped[str | None] = mapped_column(Text)
    benefits: Mapped[str | None] = mapped_column(Text)
    urgency_triggers: Mapped[str | None] = mapped_column(Text)
    scarcity_triggers: Mapped[str | None] = mapped_column(Text)
    lead_magnets: Mapped[str | None] = mapped_column(Text)
    social_proof: Mapped[str | None] = mapped_column(Text)
    page_sections: Mapped[str | None] = mapped_column(Text)
    raw_text: Mapped[str | None] = mapped_column(Text)
    extracted_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(UTC))

    landing_page: Mapped[LandingPage] = relationship(back_populates="extracted_offer")


class OfferPattern(Base):
    """Aggregated repeated patterns across a niche or all niches."""

    __tablename__ = "offer_patterns"
    __table_args__ = (
        UniqueConstraint("niche", "pattern_type", "pattern_value", name="uq_offer_pattern"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    niche: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    pattern_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    pattern_value: Mapped[str] = mapped_column(Text, nullable=False)
    frequency: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    example_urls: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(UTC))
