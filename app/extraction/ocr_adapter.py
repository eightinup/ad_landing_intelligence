"""Optional OCR abstraction for image-heavy landing pages."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path


class BaseOCRAdapter(ABC):
    """OCR adapter interface used by future screenshot extraction workflows."""

    @abstractmethod
    def extract_text(self, image_path: str | Path) -> str:
        """Extract text from a screenshot image."""


class NullOCRAdapter(BaseOCRAdapter):
    """Safe default OCR adapter that requires no third-party OCR runtime."""

    def extract_text(self, image_path: str | Path) -> str:
        return ""


class TesseractOCRAdapter(BaseOCRAdapter):
    """Optional pytesseract adapter, enabled only when dependencies are installed."""

    def extract_text(self, image_path: str | Path) -> str:
        try:
            import pytesseract
            from PIL import Image
        except ImportError as exc:  # pragma: no cover - optional dependency
            raise RuntimeError("Install pytesseract and pillow to enable OCR.") from exc
        return pytesseract.image_to_string(Image.open(image_path))


class EasyOCRAdapter(BaseOCRAdapter):
    """Optional EasyOCR adapter for local OCR experiments."""

    def __init__(self, languages: list[str] | None = None) -> None:
        self.languages = languages or ["en", "ru"]

    def extract_text(self, image_path: str | Path) -> str:
        try:
            import easyocr
        except ImportError as exc:  # pragma: no cover - optional dependency
            raise RuntimeError("Install easyocr to enable EasyOCR extraction.") from exc
        reader = easyocr.Reader(self.languages)
        return "\n".join(reader.readtext(str(image_path), detail=0))
