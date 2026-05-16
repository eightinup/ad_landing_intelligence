from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from app.analysis.cta_analyzer import CTAAnalyzer
from dashboard.data_loader import load_records, page_setup, patterns_dataframe


page_setup("CTA Intelligence")
st.title("CTA Intelligence")

records = load_records()
cta_rows = CTAAnalyzer().top_ctas(records, limit=40)
cta_frame = pd.DataFrame(cta_rows)

if cta_frame.empty:
    st.warning("No CTA data found.")
    st.stop()

left, right = st.columns([1.2, 1])
with left:
    fig = px.bar(
        cta_frame.head(15).sort_values("frequency"),
        x="frequency",
        y="cta",
        orientation="h",
        color="category",
        color_discrete_sequence=["#0f766e", "#2563eb", "#f97316", "#9333ea", "#64748b", "#dc2626", "#0891b2"],
    )
    fig.update_layout(height=520, margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig, use_container_width=True)

with right:
    category_counts = CTAAnalyzer().category_counts(records)
    category_frame = pd.DataFrame(
        [{"category": key, "frequency": value} for key, value in category_counts.items()]
    )
    fig = px.pie(
        category_frame,
        names="category",
        values="frequency",
        hole=0.42,
        color_discrete_sequence=["#0f766e", "#2563eb", "#f97316", "#9333ea", "#64748b"],
    )
    fig.update_layout(height=520, margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig, use_container_width=True)

st.subheader("CTA Examples")
st.dataframe(cta_frame, use_container_width=True, hide_index=True)

st.subheader("Stored CTA Patterns")
patterns = patterns_dataframe("cta")
st.dataframe(patterns[["niche", "pattern_value", "frequency", "example_urls"]], use_container_width=True, hide_index=True)
