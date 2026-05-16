from __future__ import annotations

import plotly.express as px
import streamlit as st

from dashboard.data_loader import page_setup, patterns_dataframe


page_setup("Landing Page Pattern Intelligence")
st.title("Landing Page Pattern Intelligence")

patterns = patterns_dataframe("section_order")
if patterns.empty:
    st.warning("No section order patterns found.")
    st.stop()

scope = st.selectbox("Scope", ["all", *sorted(value for value in patterns["niche"].unique() if value != "all")])
filtered = patterns[patterns["niche"] == scope]

fig = px.bar(
    filtered.head(12).sort_values("frequency"),
    x="frequency",
    y="pattern_value",
    orientation="h",
    color="frequency",
    color_continuous_scale=["#38bdf8", "#f97316"],
    labels={"pattern_value": "Section Order", "frequency": "Frequency"},
)
fig.update_layout(height=560, margin=dict(l=10, r=10, t=20, b=10), coloraxis_showscale=False)
st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    filtered[["niche", "pattern_value", "frequency", "example_urls"]],
    use_container_width=True,
    hide_index=True,
)
