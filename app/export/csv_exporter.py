"""CSV export helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from app.analysis.report_builder import records_to_dataframe


def export_records_csv(records: list[dict[str, Any]], output_path: str | Path) -> Path:
    """Export extracted offer records to CSV."""

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    records_to_dataframe(records).to_csv(path, index=False)
    return path


def export_patterns_csv(patterns: list[dict[str, Any]], output_path: str | Path) -> Path:
    """Export pattern rows to CSV."""

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(patterns).to_csv(path, index=False)
    return path
