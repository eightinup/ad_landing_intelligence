"""HTML parsing helpers for landing page intelligence extraction."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

try:
    from bs4 import BeautifulSoup
except ImportError:  # pragma: no cover - requirements install BeautifulSoup
    BeautifulSoup = None  # type: ignore[assignment]

from app.extraction.pattern_keywords import SECTION_KEYWORDS
from app.extraction.text_cleaner import clean_lines, dedupe_keep_order, normalize_whitespace


@dataclass
class HtmlExtractionResult:
    """Parsed HTML metadata and visible marketing text."""

    title: str | None = None
    meta_description: str | None = None
    visible_text: str = ""
    buttons: list[str] = field(default_factory=list)
    links: list[str] = field(default_factory=list)
    headings: list[str] = field(default_factory=list)
    section_names: list[str] = field(default_factory=list)


class HtmlLandingPageExtractor:
    """Extract text, controls, and structural hints from HTML."""

    def parse(self, html: str) -> HtmlExtractionResult:
        """Parse a raw HTML snapshot into extraction-ready signals."""

        if not html or BeautifulSoup is None:
            return HtmlExtractionResult(visible_text=normalize_whitespace(html or ""))

        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "noscript", "svg"]):
            tag.decompose()

        title = soup.title.get_text(" ", strip=True) if soup.title else None
        meta = soup.find("meta", attrs={"name": "description"})
        meta_description = None
        if meta is not None:
            meta_description = str(meta.get("content", "")).strip() or None

        buttons = self._extract_buttons(soup)
        links = self._extract_links(soup)
        headings = self._extract_headings(soup)
        visible_text = normalize_whitespace(soup.get_text("\n", strip=True))
        section_names = self._detect_sections(headings + clean_lines(visible_text))

        return HtmlExtractionResult(
            title=title,
            meta_description=meta_description,
            visible_text=visible_text,
            buttons=buttons,
            links=links,
            headings=headings,
            section_names=section_names,
        )

    @staticmethod
    def _extract_buttons(soup: Any) -> list[str]:
        values: list[str] = []
        selectors = ["button", "[role='button']", "input[type='submit']", "a.btn", "a.button"]
        for selector in selectors:
            for element in soup.select(selector):
                text = element.get("value") or element.get_text(" ", strip=True)
                if text:
                    values.append(text)
        return dedupe_keep_order(values, max_items=80)

    @staticmethod
    def _extract_links(soup: Any) -> list[str]:
        values: list[str] = []
        for element in soup.find_all("a"):
            text = element.get_text(" ", strip=True)
            if text:
                values.append(text)
        return dedupe_keep_order(values, max_items=120)

    @staticmethod
    def _extract_headings(soup: Any) -> list[str]:
        headings: list[str] = []
        for element in soup.find_all(["h1", "h2", "h3"]):
            text = element.get_text(" ", strip=True)
            if text:
                headings.append(text)
        return dedupe_keep_order(headings, max_items=60)

    @staticmethod
    def _detect_sections(lines: list[str]) -> list[str]:
        detected: list[str] = []
        for line in lines:
            lower_line = line.lower()
            for section, keywords in SECTION_KEYWORDS.items():
                if any(keyword in lower_line for keyword in keywords):
                    detected.append(section.title())
        if detected and detected[0] != "Hero":
            detected.insert(0, "Hero")
        elif not detected and lines:
            detected.append("Hero")
        return dedupe_keep_order(detected, max_items=12)
