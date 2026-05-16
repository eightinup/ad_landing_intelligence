from __future__ import annotations

from pathlib import Path

import streamlit as st

from dashboard.data_loader import PROJECT_ROOT, list_to_text, load_dataframe, page_setup


page_setup("Screenshots Gallery")
st.title("Screenshots Gallery")

frame = load_dataframe()
if frame.empty:
    st.warning("No screenshots found.")
    st.stop()

niche = st.multiselect("Niche", sorted(frame["niche"].dropna().unique()))
filtered = frame[frame["niche"].isin(niche)] if niche else frame

for start in range(0, len(filtered), 3):
    cols = st.columns(3)
    for col, (_, row) in zip(cols, filtered.iloc[start : start + 3].iterrows()):
        screenshot_path = PROJECT_ROOT / str(row.get("screenshot_path") or "")
        with col:
            st.subheader(str(row.get("brand") or "Unknown"))
            st.caption(f"{row.get('niche')} · {row.get('price') or 'No price detected'}")
            if screenshot_path.exists():
                st.image(str(screenshot_path), use_container_width=True)
            st.write(row.get("headline") or "")
            st.write(list_to_text(row.get("cta_buttons")))
            st.link_button("Open URL", str(row.get("url")))
