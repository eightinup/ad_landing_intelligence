from __future__ import annotations

from pathlib import Path

import streamlit as st

from dashboard.data_loader import PROJECT_ROOT, list_to_text, load_dataframe, page_setup


page_setup("Landing Pages")
st.title("Landing Pages")

frame = load_dataframe()
if frame.empty:
    st.warning("No landing pages found.")
    st.stop()

filters = st.columns(4)
niche = filters[0].multiselect("Niche", sorted(frame["niche"].dropna().unique()))
brand = filters[1].multiselect("Brand", sorted(frame["brand"].dropna().unique()))
price_state = filters[2].selectbox("Price", ["All", "Detected", "Not detected"])
cta_keyword = filters[3].text_input("CTA keyword")

filtered = frame.copy()
if niche:
    filtered = filtered[filtered["niche"].isin(niche)]
if brand:
    filtered = filtered[filtered["brand"].isin(brand)]
if price_state == "Detected":
    filtered = filtered[filtered["price"].fillna("").astype(str).str.len() > 0]
elif price_state == "Not detected":
    filtered = filtered[filtered["price"].fillna("").astype(str).str.len() == 0]
if cta_keyword:
    filtered = filtered[
        filtered["cta_buttons_text"].str.contains(cta_keyword, case=False, na=False)
    ]

table = filtered[
    [
        "brand",
        "niche",
        "url",
        "headline",
        "price",
        "cta_buttons_text",
        "screenshot_path",
        "status_code",
        "error_message",
    ]
].rename(columns={"cta_buttons_text": "cta"})

st.dataframe(table, use_container_width=True, hide_index=True)

st.subheader("Screenshot Preview")
preview_rows = filtered.head(6).to_dict(orient="records")
for row_group_start in range(0, len(preview_rows), 3):
    cols = st.columns(3)
    for col, row in zip(cols, preview_rows[row_group_start : row_group_start + 3]):
        path = PROJECT_ROOT / str(row.get("screenshot_path", ""))
        with col:
            st.caption(f"{row['brand']} · {row['niche']}")
            if path.exists():
                st.image(str(path), use_container_width=True)
            st.write(row.get("headline") or "")
            st.write(list_to_text(row.get("cta_buttons")))
