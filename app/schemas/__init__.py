"""Pydantic schemas used across scraper, extraction, and analysis layers."""

from app.schemas.offer_schema import ExtractedOfferData, OfferPatternData, ScrapedPageData, ScrapeTarget

__all__ = ["ExtractedOfferData", "OfferPatternData", "ScrapedPageData", "ScrapeTarget"]
