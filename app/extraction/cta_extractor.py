"""CTA extraction and classification helpers."""

from __future__ import annotations

import re
from collections.abc import Iterable

from app.extraction.pattern_keywords import CTA_KEYWORDS
from app.extraction.text_cleaner import clean_lines, dedupe_keep_order, normalize_whitespace


CTA_CATEGORIES: dict[str, list[str]] = {
    "buy now": ["buy now", "order now", "купить"],
    "get access": ["get access", "claim offer", "получить доступ"],
    "book call": ["book a call", "schedule", "consultation", "оставить заявку", "записаться"],
    "download": ["download", "скачать"],
    "sign up": ["sign up", "join now", "register", "зарегистрироваться"],
    "start trial": ["start free trial", "free trial", "начать"],
    "learn more": ["learn more"],
}


def classify_cta(phrase: str) -> str:
    """Classify a CTA phrase into a marketing category."""

    lower_phrase = phrase.lower()
    for category, keywords in CTA_CATEGORIES.items():
        if any(keyword in lower_phrase for keyword in keywords):
            return category
    return "other"


def _looks_like_cta(value: str) -> bool:
    lower_value = normalize_whitespace(value).lower()
    if len(lower_value) < 3 or len(lower_value) > 90:
        return False
    return any(keyword in lower_value for keyword in CTA_KEYWORDS)


def extract_cta_candidates(
    *,
    buttons: Iterable[str] | None = None,
    links: Iterable[str] | None = None,
    visible_text: str = "",
    max_items: int = 20,
) -> list[str]:
    """Find likely call-to-action phrases from controls and visible text."""

    candidates: list[str] = []
    for value in list(buttons or []) + list(links or []):
        if _looks_like_cta(value):
            candidates.append(value)

    keyword_pattern = re.compile("|".join(re.escape(keyword) for keyword in CTA_KEYWORDS), re.IGNORECASE)
    for line in clean_lines(visible_text):
        if keyword_pattern.search(line) and len(line) <= 110:
            candidates.append(line)
        else:
            for match in keyword_pattern.finditer(line):
                candidates.append(match.group(0))

    return dedupe_keep_order(candidates, max_items=max_items)
