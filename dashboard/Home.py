from __future__ import annotations

import plotly.express as px
import pandas as pd
import streamlit as st

from dashboard.data_loader import load_dataframe, page_setup, patterns_dataframe, summary_metrics


page_setup("Ad & Landing Page Intelligence")

st.title("Ad & Landing Page Intelligence System")

summary = summary_metrics()
metric_cols = st.columns(6)
metric_cols[0].metric("Pages", summary["total_pages"])
metric_cols[1].metric("Successful", summary["successful_scrapes"])
metric_cols[2].metric("Failed", summary["failed_scrapes"])
metric_cols[3].metric("Niches", summary["niche_count"])
metric_cols[4].metric("Brands", summary["brand_count"])
metric_cols[5].metric("Avg CTAs", summary["average_cta_count"])

st.metric("Most Common CTA", summary["most_common_cta"])

frame = load_dataframe()
cta_patterns = patterns_dataframe("cta").head(12)
section_patterns = patterns_dataframe("section_order").head(8)

left, right = st.columns([1.2, 1])
with left:
    st.subheader("Top CTA Phrases")
    if not cta_patterns.empty:
        fig = px.bar(
            cta_patterns.sort_values("frequency"),
            x="frequency",
            y="pattern_value",
            orientation="h",
            color="frequency",
            color_continuous_scale=["#38bdf8", "#f97316"],
            labels={"pattern_value": "CTA", "frequency": "Frequency"},
        )
        fig.update_layout(height=420, margin=dict(l=10, r=10, t=20, b=10), coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Run `python -m app.cli analyze` to generate CTA patterns.")

with right:
    st.subheader("Portfolio Mix")
    if not frame.empty:
        niche_counts = frame["niche"].value_counts().reset_index()
        niche_counts.columns = ["niche", "pages"]
        fig = px.pie(
            niche_counts,
            names="niche",
            values="pages",
            hole=0.45,
            color_discrete_sequence=["#0f766e", "#2563eb", "#f97316", "#9333ea", "#64748b"],
        )
        fig.update_layout(height=420, margin=dict(l=10, r=10, t=20, b=10))
        st.plotly_chart(fig, use_container_width=True)

st.subheader("Dominant Page Structure Patterns")
if not section_patterns.empty:
    st.dataframe(
        section_patterns[["niche", "pattern_value", "frequency", "example_urls"]],
        use_container_width=True,
        hide_index=True,
    )
else:
    st.dataframe(pd.DataFrame(), use_container_width=True)
