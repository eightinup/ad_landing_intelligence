"""Shared dashboard data loading utilities."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.analysis.pattern_analyzer import OfferPatternAnalyzer  # noqa: E402
from app.analysis.report_builder import build_summary, records_to_dataframe  # noqa: E402
from app.database.repositories import OfferRepository, PatternRepository  # noqa: E402
from app.database.session import SessionLocal, init_db  # noqa: E402
from app.sample_data import load_sample_data  # noqa: E402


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


def _ensure_data() -> None:
    init_db()
    with SessionLocal() as session:
        records = OfferRepository(session).list_joined_records()
    if not records:
        load_sample_data()
    with SessionLocal() as session:
        records = OfferRepository(session).list_joined_records()
        patterns = PatternRepository(session).list_all()
        if records and not patterns:
            pattern_rows = OfferPatternAnalyzer().analyze(records)
            PatternRepository(session).replace_all(pattern_rows)
            session.commit()


@st.cache_data(ttl=30)
def load_records() -> list[dict[str, Any]]:
    """Load denormalized offer records for dashboard pages."""

    _ensure_data()
    with SessionLocal() as session:
        return OfferRepository(session).list_joined_records()


@st.cache_data(ttl=30)
def load_patterns() -> list[dict[str, Any]]:
    """Load analyzed pattern rows for dashboard pages."""

    _ensure_data()
    with SessionLocal() as session:
        return PatternRepository(session).list_all()


@st.cache_data(ttl=30)
def load_dataframe() -> pd.DataFrame:
    """Load dashboard-ready offer table."""

    return records_to_dataframe(load_records())


def page_setup(title: str) -> None:
    """Apply shared Streamlit page settings and styling."""

    st.set_page_config(page_title=title, layout="wide")
    st.markdown(
        """
        <style>
        .block-container {padding-top: 1.5rem; padding-bottom: 3rem;}
        div[data-testid="stMetric"] {
            background: #ffffff;
            border: 1px solid #e5e7eb;
            border-radius: 8px;
            padding: 14px 16px;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        }
        h1, h2, h3 {letter-spacing: 0;}
        .small-label {font-size: 0.82rem; color: #64748b;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def summary_metrics() -> dict[str, Any]:
    """Return cached overview metrics."""

    return build_summary(load_records())


def list_to_text(values: Any) -> str:
    """Render a list-like dashboard value as readable text."""

    if isinstance(values, list):
        return ", ".join(str(value) for value in values)
    return str(values or "")


def patterns_dataframe(pattern_type: str | None = None) -> pd.DataFrame:
    """Return patterns as a DataFrame, optionally filtered by type."""

    frame = pd.DataFrame(load_patterns())
    if frame.empty or pattern_type is None:
        return frame
    return frame[frame["pattern_type"] == pattern_type].copy()
