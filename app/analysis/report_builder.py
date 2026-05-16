"""Build dashboard-ready report datasets."""

from __future__ import annotations

from typing import Any

import pandas as pd

from app.analysis.cta_analyzer import CTAAnalyzer
from app.analysis.pricing_analyzer import PricingAnalyzer


def records_to_dataframe(records: list[dict[str, Any]]) -> pd.DataFrame:
    """Convert joined offer records to a pandas DataFrame for reporting."""

    frame = pd.DataFrame(records)
    if frame.empty:
        return frame
    for column in [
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
    ]:
        if column in frame.columns:
            frame[f"{column}_text"] = frame[column].apply(lambda values: ", ".join(values or []))
    return frame


def build_summary(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Build high-level metrics for the Streamlit overview page."""

    total = len(records)
    successful = len([record for record in records if not record.get("error_message")])
    failed = total - successful
    brands = {record.get("brand") for record in records if record.get("brand")}
    niches = {record.get("niche") for record in records if record.get("niche")}
    cta_counts = [len(record.get("cta_buttons", []) or []) for record in records]
    cta_analyzer = CTAAnalyzer()
    top_ctas = cta_analyzer.top_ctas(records, limit=1)
    return {
        "total_pages": total,
        "successful_scrapes": successful,
        "failed_scrapes": failed,
        "brand_count": len(brands),
        "niche_count": len(niches),
        "average_cta_count": round(sum(cta_counts) / total, 2) if total else 0,
        "most_common_cta": top_ctas[0]["cta"] if top_ctas else "n/a",
    }


def build_report_bundle(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Build a compact report object used by exports and dashboards."""

    return {
        "summary": build_summary(records),
        "top_ctas": CTAAnalyzer().top_ctas(records),
        "cta_categories": CTAAnalyzer().category_counts(records),
        "top_prices": PricingAnalyzer().top_prices(records),
        "discounts": PricingAnalyzer().discount_counts(records),
    }
