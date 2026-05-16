"""Price and discount extraction heuristics."""

from __future__ import annotations

import re
from dataclasses import dataclass

from app.extraction.text_cleaner import dedupe_keep_order, normalize_whitespace


CURRENCY_SYMBOLS = r"[$€₸₽]"
CURRENCY_CODES = r"(?:USD|EUR|KZT|RUB)"
PRICE_VALUE = r"(?:\d{1,3}(?:[ ,]\d{3})+|\d{2,6})(?:[.,]\d{1,2})?"

PRICE_PATTERNS = [
    re.compile(rf"{CURRENCY_SYMBOLS}\s?{PRICE_VALUE}", re.IGNORECASE),
    re.compile(rf"{PRICE_VALUE}\s?{CURRENCY_SYMBOLS}", re.IGNORECASE),
    re.compile(rf"{PRICE_VALUE}\s?{CURRENCY_CODES}\b", re.IGNORECASE),
    re.compile(rf"\b{CURRENCY_CODES}\s?{PRICE_VALUE}", re.IGNORECASE),
]

CONTEXTUAL_NUMBER_RE = re.compile(
    rf"(?:price|today|only|just|from|for|investment|cost|стоимость|цена|сегодня|всего|только)\D{{0,18}}({PRICE_VALUE})",
    re.IGNORECASE,
)
DISCOUNT_RE = re.compile(
    r"(\b\d{1,3}\s?%\s?(?:off|discount|скидка)?|(?:save|экономия)\s?\d{1,3}\s?%)",
    re.IGNORECASE,
)
OLD_PRICE_CONTEXT = re.compile(
    r"(old price|regular price|was|before|normally|instead of|старая цена|обычная цена|раньше|вместо)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class PriceExtractionResult:
    """Structured output for pricing heuristics."""

    price: str | None
    old_price: str | None
    discount: str | None
    candidates: list[str]


def extract_price_candidates(text: str) -> list[str]:
    """Extract currency-like price strings and contextual numeric prices."""

    normalized = normalize_whitespace(text)
    candidates: list[str] = []
    for pattern in PRICE_PATTERNS:
        candidates.extend(match.group(0).strip() for match in pattern.finditer(normalized))

    for match in CONTEXTUAL_NUMBER_RE.finditer(normalized):
        value = match.group(1).strip()
        if not re.fullmatch(r"(?:19|20)\d{2}", value):
            candidates.append(value)

    return dedupe_keep_order(candidates, max_items=20)


def extract_discount(text: str) -> str | None:
    """Extract a percentage discount phrase if one is present."""

    match = DISCOUNT_RE.search(text)
    return normalize_whitespace(match.group(0)) if match else None


def extract_prices(text: str) -> PriceExtractionResult:
    """Return current price, old price, discount, and raw candidate list."""

    normalized = normalize_whitespace(text)
    candidates = extract_price_candidates(normalized)
    discount = extract_discount(normalized)
    old_price: str | None = None

    for candidate in candidates:
        index = normalized.lower().find(candidate.lower())
        before_candidate = normalized[max(0, index - 90) : index]
        if OLD_PRICE_CONTEXT.search(before_candidate):
            old_price = candidate
            break

    current_price = next((price for price in candidates if price != old_price), None)
    if current_price is None and candidates:
        current_price = candidates[0]

    return PriceExtractionResult(
        price=current_price,
        old_price=old_price,
        discount=discount,
        candidates=candidates,
    )
