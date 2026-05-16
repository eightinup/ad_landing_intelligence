"""Portfolio-level offer pattern analysis."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

from app.extraction.text_cleaner import top_repeated_words
from app.schemas.offer_schema import OfferPatternData


STOPWORDS = {
    "with",
    "that",
    "your",
    "from",
    "this",
    "have",
    "will",
    "into",
    "free",
    "only",
    "now",
    "для",
    "как",
    "что",
    "это",
    "или",
    "без",
}


class OfferPatternAnalyzer:
    """Find repeated offer, CTA, pricing, and page structure patterns."""

    LIST_FIELDS = {
        "cta": "cta_buttons",
        "bonus": "bonuses",
        "guarantee": "guarantees",
        "pain_point": "pain_points",
        "benefit": "benefits",
        "urgency": "urgency_triggers",
        "scarcity": "scarcity_triggers",
        "lead_magnet": "lead_magnets",
        "social_proof": "social_proof",
    }

    def analyze(self, records: list[dict[str, Any]], *, top_n: int = 25) -> list[OfferPatternData]:
        """Return pattern rows across all records and per niche."""

        patterns: list[OfferPatternData] = []
        patterns.extend(self._analyze_scope(records, niche="all", top_n=top_n))

        niches = sorted({str(record.get("niche")) for record in records if record.get("niche")})
        for niche in niches:
            niche_records = [record for record in records if str(record.get("niche")) == niche]
            patterns.extend(self._analyze_scope(niche_records, niche=niche, top_n=top_n))
        return patterns

    def _analyze_scope(
        self,
        records: list[dict[str, Any]],
        *,
        niche: str,
        top_n: int,
    ) -> list[OfferPatternData]:
        patterns: list[OfferPatternData] = []
        for pattern_type, field_name in self.LIST_FIELDS.items():
            patterns.extend(self._list_field_patterns(records, niche, pattern_type, field_name, top_n))

        patterns.extend(self._single_field_patterns(records, niche, "price", top_n))
        patterns.extend(self._single_field_patterns(records, niche, "discount", top_n))
        patterns.extend(self._headline_word_patterns(records, niche, top_n))
        patterns.extend(self._section_order_patterns(records, niche, top_n))
        return patterns

    @staticmethod
    def _list_field_patterns(
        records: list[dict[str, Any]],
        niche: str,
        pattern_type: str,
        field_name: str,
        top_n: int,
    ) -> list[OfferPatternData]:
        counter: Counter[str] = Counter()
        examples: dict[str, list[str]] = defaultdict(list)
        for record in records:
            for value in record.get(field_name, []) or []:
                normalized = str(value).strip()
                if not normalized:
                    continue
                counter[normalized] += 1
                if len(examples[normalized]) < 5:
                    examples[normalized].append(str(record.get("url", "")))
        return [
            OfferPatternData(
                niche=niche,
                pattern_type=pattern_type,
                pattern_value=value,
                frequency=frequency,
                example_urls=examples[value],
            )
            for value, frequency in counter.most_common(top_n)
        ]

    @staticmethod
    def _single_field_patterns(
        records: list[dict[str, Any]],
        niche: str,
        field_name: str,
        top_n: int,
    ) -> list[OfferPatternData]:
        counter: Counter[str] = Counter()
        examples: dict[str, list[str]] = defaultdict(list)
        for record in records:
            value = record.get(field_name)
            if not value:
                continue
            normalized = str(value)
            counter[normalized] += 1
            if len(examples[normalized]) < 5:
                examples[normalized].append(str(record.get("url", "")))
        return [
            OfferPatternData(
                niche=niche,
                pattern_type=field_name,
                pattern_value=value,
                frequency=frequency,
                example_urls=examples[value],
            )
            for value, frequency in counter.most_common(top_n)
        ]

    @staticmethod
    def _headline_word_patterns(
        records: list[dict[str, Any]],
        niche: str,
        top_n: int,
    ) -> list[OfferPatternData]:
        counter: Counter[str] = Counter()
        examples: dict[str, list[str]] = defaultdict(list)
        for record in records:
            headline = str(record.get("headline") or "")
            for word in top_repeated_words(headline, stopwords=STOPWORDS):
                counter[word] += 1
                if len(examples[word]) < 5:
                    examples[word].append(str(record.get("url", "")))
        return [
            OfferPatternData(
                niche=niche,
                pattern_type="headline_word",
                pattern_value=word,
                frequency=frequency,
                example_urls=examples[word],
            )
            for word, frequency in counter.most_common(top_n)
        ]

    @staticmethod
    def _section_order_patterns(
        records: list[dict[str, Any]],
        niche: str,
        top_n: int,
    ) -> list[OfferPatternData]:
        counter: Counter[str] = Counter()
        examples: dict[str, list[str]] = defaultdict(list)
        for record in records:
            sections = record.get("page_sections", []) or []
            if not sections:
                continue
            value = " -> ".join(str(section) for section in sections)
            counter[value] += 1
            if len(examples[value]) < 5:
                examples[value].append(str(record.get("url", "")))
        return [
            OfferPatternData(
                niche=niche,
                pattern_type="section_order",
                pattern_value=value,
                frequency=frequency,
                example_urls=examples[value],
            )
            for value, frequency in counter.most_common(top_n)
        ]
