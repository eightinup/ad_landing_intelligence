"""Excel export helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from app.analysis.report_builder import build_report_bundle, records_to_dataframe


def export_excel_report(
    records: list[dict[str, Any]],
    patterns: list[dict[str, Any]],
    output_path: str | Path,
) -> Path:
    """Export a multi-sheet competitive intelligence workbook."""

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    bundle = build_report_bundle(records)
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        records_to_dataframe(records).to_excel(writer, sheet_name="Extracted Offers", index=False)
        pd.DataFrame(patterns).to_excel(writer, sheet_name="Offer Patterns", index=False)
        pd.DataFrame([bundle["summary"]]).to_excel(writer, sheet_name="Summary", index=False)
        pd.DataFrame(bundle["top_ctas"]).to_excel(writer, sheet_name="CTA Intelligence", index=False)
        pd.DataFrame(bundle["top_prices"]).to_excel(writer, sheet_name="Pricing", index=False)
    return path
