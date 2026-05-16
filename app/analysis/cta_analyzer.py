"""CTA aggregation and categorization helpers."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

from app.extraction.cta_extractor import classify_cta


class CTAAnalyzer:
    """Analyze repeated CTA phrases and categories across offers."""

    def top_ctas(self, records: list[dict[str, Any]], *, limit: int = 20) -> list[dict[str, Any]]:
        counter: Counter[str] = Counter()
        examples: dict[str, list[str]] = defaultdict(list)
        for record in records:
            for cta in record.get("cta_buttons", []) or []:
                counter[cta] += 1
                if len(examples[cta]) < 5:
                    examples[cta].append(record.get("url", ""))
        return [
            {
                "cta": cta,
                "category": classify_cta(cta),
                "frequency": frequency,
                "example_urls": examples[cta],
            }
            for cta, frequency in counter.most_common(limit)
        ]

    def category_counts(self, records: list[dict[str, Any]]) -> dict[str, int]:
        counter: Counter[str] = Counter()
        for record in records:
            for cta in record.get("cta_buttons", []) or []:
                counter[classify_cta(cta)] += 1
        return dict(counter)
