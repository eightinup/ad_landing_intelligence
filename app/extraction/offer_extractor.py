"""High-level offer extraction orchestration."""

from __future__ import annotations

from app.extraction.cta_extractor import extract_cta_candidates
from app.extraction.html_extractor import HtmlLandingPageExtractor
from app.extraction.pattern_keywords import (
    BENEFIT_KEYWORDS,
    BONUS_KEYWORDS,
    GUARANTEE_KEYWORDS,
    LEAD_MAGNET_KEYWORDS,
    PAIN_POINT_KEYWORDS,
    SCARCITY_KEYWORDS,
    SOCIAL_PROOF_KEYWORDS,
    URGENCY_KEYWORDS,
)
from app.extraction.price_extractor import extract_prices
from app.extraction.text_cleaner import clean_lines, dedupe_keep_order, extract_keyword_lines, normalize_whitespace
from app.schemas.offer_schema import ExtractedOfferData


class OfferExtractor:
    """Extract structured competitor offer intelligence from HTML and text."""

    def __init__(self) -> None:
        self.html_extractor = HtmlLandingPageExtractor()

    def extract(
        self,
        *,
        html: str = "",
        visible_text: str = "",
        page_title: str | None = None,
        buttons: list[str] | None = None,
        links: list[str] | None = None,
    ) -> ExtractedOfferData:
        """Extract a structured offer object using deterministic heuristics."""

        html_result = self.html_extractor.parse(html)
        merged_text = normalize_whitespace(
            "\n".join(
                value
                for value in [
                    page_title or html_result.title or "",
                    html_result.meta_description or "",
                    visible_text or "",
                    html_result.visible_text or "",
                ]
                if value
            )
        )
        merged_buttons = dedupe_keep_order([*(buttons or []), *html_result.buttons], max_items=100)
        merged_links = dedupe_keep_order([*(links or []), *html_result.links], max_items=120)
        headings = html_result.headings
        lines = clean_lines(merged_text)
        price_result = extract_prices(merged_text)

        headline = self._select_headline(headings, lines, page_title or html_result.title)
        subheadline = self._select_subheadline(headline, headings, lines)
        product_name = self._select_product_name(headline, page_title or html_result.title)

        return ExtractedOfferData(
            headline=headline,
            subheadline=subheadline,
            product_name=product_name,
            price=price_result.price,
            old_price=price_result.old_price,
            discount=price_result.discount,
            cta_buttons=extract_cta_candidates(
                buttons=merged_buttons,
                links=merged_links,
                visible_text=merged_text,
            ),
            bonuses=extract_keyword_lines(merged_text, BONUS_KEYWORDS),
            guarantees=extract_keyword_lines(merged_text, GUARANTEE_KEYWORDS),
            pain_points=extract_keyword_lines(merged_text, PAIN_POINT_KEYWORDS),
            benefits=extract_keyword_lines(merged_text, BENEFIT_KEYWORDS),
            urgency_triggers=extract_keyword_lines(merged_text, URGENCY_KEYWORDS),
            scarcity_triggers=extract_keyword_lines(merged_text, SCARCITY_KEYWORDS),
            lead_magnets=extract_keyword_lines(merged_text, LEAD_MAGNET_KEYWORDS),
            social_proof=extract_keyword_lines(merged_text, SOCIAL_PROOF_KEYWORDS),
            page_sections=html_result.section_names or self._fallback_sections(merged_text),
            raw_text=merged_text[:30000],
        )

    @staticmethod
    def _select_headline(
        headings: list[str],
        lines: list[str],
        page_title: str | None,
    ) -> str | None:
        for candidate in headings + lines[:10]:
            if 12 <= len(candidate) <= 160:
                return candidate
        return page_title

    @staticmethod
    def _select_subheadline(headline: str | None, headings: list[str], lines: list[str]) -> str | None:
        candidates = headings[1:] + lines[:18]
        for candidate in candidates:
            if candidate == headline:
                continue
            if 18 <= len(candidate) <= 220:
                return candidate
        return None

    @staticmethod
    def _select_product_name(headline: str | None, page_title: str | None) -> str | None:
        source = page_title or headline
        if not source:
            return None
        for separator in ["|", "-", "–", "—", ":"]:
            if separator in source:
                source = source.split(separator)[0]
                break
        return source.strip()[:120] or None

    @staticmethod
    def _fallback_sections(text: str) -> list[str]:
        sections = ["Hero"]
        lowered = text.lower()
        checks = [
            ("Pain", ["tired of", "problem", "struggling", "проблема"]),
            ("Benefits", ["benefit", "increase", "save time", "результат"]),
            ("Testimonials", ["testimonial", "reviews", "отзывы"]),
            ("Pricing", ["price", "$", "€", "₸", "₽", "стоимость"]),
            ("Guarantee", ["guarantee", "refund", "гарантия"]),
            ("FAQ", ["faq", "questions", "вопросы"]),
            ("CTA", ["buy now", "get started", "book a call", "купить"]),
        ]
        for name, keywords in checks:
            if any(keyword in lowered for keyword in keywords):
                sections.append(name)
        return dedupe_keep_order(sections)
