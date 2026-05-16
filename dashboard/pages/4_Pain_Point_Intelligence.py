from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.data_loader import load_dataframe, page_setup, patterns_dataframe


page_setup("Pain Point Intelligence")
st.title("Pain Point Intelligence")

patterns = patterns_dataframe("pain_point")
frame = load_dataframe()

if patterns.empty:
    st.warning("No pain point patterns found.")
    st.stop()

top_patterns = patterns.head(20)
fig = px.bar(
    top_patterns.sort_values("frequency"),
    x="frequency",
    y="pattern_value",
    orientation="h",
    color="niche",
    color_discrete_sequence=["#0f766e", "#2563eb", "#f97316", "#9333ea", "#64748b"],
)
fig.update_layout(height=560, margin=dict(l=10, r=10, t=20, b=10))
st.plotly_chart(fig, use_container_width=True)

st.subheader("Pain Point Examples")
st.dataframe(
    patterns[["niche", "pattern_value", "frequency", "example_urls"]],
    use_container_width=True,
    hide_index=True,
)

st.subheader("Landing Pages Using Pain-Based Positioning")
pain_rows = frame[frame["pain_points"].apply(lambda values: len(values or []) > 0)]
st.dataframe(
    pain_rows[["brand", "niche", "headline", "pain_points_text", "url"]],
    use_container_width=True,
    hide_index=True,
)
