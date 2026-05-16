"""LLM extraction abstraction for future OpenAI/Claude/Gemini integration."""

from __future__ import annotations

from abc import ABC, abstractmethod

from app.schemas.offer_schema import ExtractedOfferData


class BaseLLMExtractor(ABC):
    """Interface for optional LLM-based offer extraction."""

    @abstractmethod
    def refine_offer(self, raw_text: str, heuristic_offer: ExtractedOfferData) -> ExtractedOfferData:
        """Return a refined offer object based on raw text and heuristic output."""


class NullLLMExtractor(BaseLLMExtractor):
    """No-op adapter so the system works with no paid API keys."""

    def refine_offer(self, raw_text: str, heuristic_offer: ExtractedOfferData) -> ExtractedOfferData:
        return heuristic_offer
