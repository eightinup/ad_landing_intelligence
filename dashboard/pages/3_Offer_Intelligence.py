from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from app.analysis.pricing_analyzer import PricingAnalyzer
from dashboard.data_loader import load_dataframe, load_records, page_setup, patterns_dataframe


page_setup("Offer Intelligence")
st.title("Offer Intelligence")

records = load_records()
frame = load_dataframe()

pricing = PricingAnalyzer()
price_frame = pd.DataFrame(pricing.top_prices(records))
discount_frame = pd.DataFrame(pricing.discount_counts(records))

cols = st.columns(3)
cols[0].metric("Prices Detected", int(frame["price"].fillna("").astype(str).str.len().gt(0).sum()))
cols[1].metric("Discounts Detected", int(frame["discount"].fillna("").astype(str).str.len().gt(0).sum()))
cols[2].metric("Guarantee Mentions", int(frame["guarantees"].apply(lambda values: len(values or [])).sum()))

left, right = st.columns(2)
with left:
    st.subheader("Prices Used")
    if not price_frame.empty:
        fig = px.bar(
            price_frame,
            x="price",
            y="frequency",
            color="frequency",
            color_continuous_scale=["#38bdf8", "#f97316"],
        )
        fig.update_layout(height=380, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
    st.dataframe(price_frame, use_container_width=True, hide_index=True)

with right:
    st.subheader("Discount Patterns")
    if not discount_frame.empty:
        fig = px.bar(discount_frame, x="discount", y="frequency", color_discrete_sequence=["#0f766e"])
        fig.update_layout(height=380)
        st.plotly_chart(fig, use_container_width=True)
    st.dataframe(discount_frame, use_container_width=True, hide_index=True)

tabs = st.tabs(["Bonuses", "Guarantees", "Lead Magnets"])
for tab, pattern_type in zip(tabs, ["bonus", "guarantee", "lead_magnet"]):
    with tab:
        patterns = patterns_dataframe(pattern_type)
        if patterns.empty:
            st.info("No patterns found.")
        else:
            st.dataframe(
                patterns[["niche", "pattern_value", "frequency", "example_urls"]],
                use_container_width=True,
                hide_index=True,
            )
