"""Pricing aggregation helpers."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any


class PricingAnalyzer:
    """Analyze detected competitor pricing patterns."""

    def top_prices(self, records: list[dict[str, Any]], *, limit: int = 20) -> list[dict[str, Any]]:
        counter: Counter[str] = Counter()
        examples: dict[str, list[str]] = defaultdict(list)
        for record in records:
            price = record.get("price")
            if not price:
                continue
            counter[str(price)] += 1
            if len(examples[str(price)]) < 5:
                examples[str(price)].append(record.get("url", ""))
        return [
            {"price": price, "frequency": frequency, "example_urls": examples[price]}
            for price, frequency in counter.most_common(limit)
        ]

    def discount_counts(self, records: list[dict[str, Any]]) -> list[dict[str, Any]]:
        counter = Counter(str(record.get("discount")) for record in records if record.get("discount"))
        return [{"discount": value, "frequency": frequency} for value, frequency in counter.most_common()]
