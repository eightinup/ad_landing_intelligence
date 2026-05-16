"""Text cleaning and phrase extraction utilities."""

from __future__ import annotations

import re
from collections.abc import Iterable


SPACE_RE = re.compile(r"[ \t\r\f\v]+")
LINE_RE = re.compile(r"\n{2,}")
WORD_RE = re.compile(r"[A-Za-zА-Яа-я0-9][A-Za-zА-Яа-я0-9'’-]*")


def normalize_whitespace(text: str) -> str:
    """Collapse repeated whitespace while preserving useful line breaks."""

    text = text.replace("\xa0", " ")
    text = SPACE_RE.sub(" ", text)
    text = "\n".join(line.strip() for line in text.splitlines())
    return LINE_RE.sub("\n", text).strip()


def clean_lines(text: str, *, min_length: int = 3) -> list[str]:
    """Return normalized, unique text lines in their original order."""

    seen: set[str] = set()
    lines: list[str] = []
    for line in normalize_whitespace(text).splitlines():
        line = line.strip(" -•·|")
        key = line.lower()
        if len(line) >= min_length and key not in seen:
            seen.add(key)
            lines.append(line)
    return lines


def dedupe_keep_order(values: Iterable[str], *, max_items: int | None = None) -> list[str]:
    """Deduplicate strings case-insensitively while preserving first occurrence."""

    output: list[str] = []
    seen: set[str] = set()
    for value in values:
        cleaned = normalize_whitespace(str(value)).strip(" -•·|")
        if not cleaned:
            continue
        key = cleaned.lower()
        if key in seen:
            continue
        seen.add(key)
        output.append(cleaned)
        if max_items is not None and len(output) >= max_items:
            break
    return output


def extract_keyword_lines(
    text: str,
    keywords: Iterable[str],
    *,
    max_items: int = 12,
    max_length: int = 220,
) -> list[str]:
    """Find lines that contain at least one keyword."""

    lowered_keywords = [keyword.lower() for keyword in keywords]
    matches: list[str] = []
    for line in clean_lines(text):
        lower_line = line.lower()
        if any(keyword in lower_line for keyword in lowered_keywords):
            matches.append(line[:max_length].strip())
    return dedupe_keep_order(matches, max_items=max_items)


def top_repeated_words(text: str, *, min_length: int = 4, stopwords: set[str] | None = None) -> list[str]:
    """Return simple repeated words from a text block."""

    stopwords = stopwords or set()
    words = [match.group(0).lower() for match in WORD_RE.finditer(text)]
    return [word for word in words if len(word) >= min_length and word not in stopwords]
