from pathlib import Path

from app.extraction.offer_extractor import OfferExtractor


def test_offer_extractor_detects_core_offer_fields() -> None:
    html = Path("data/raw_html/sample_coursecraft.html").read_text(encoding="utf-8")
    offer = OfferExtractor().extract(html=html)

    assert offer.headline == "Build A Profitable Online Course In 30 Days"
    assert offer.price == "$497"
    assert offer.old_price == "$997"
    assert "Enroll Now" in offer.cta_buttons
    assert offer.guarantees
    assert "Hero" in offer.page_sections


def test_offer_extractor_handles_russian_cta_and_currency() -> None:
    html = Path("data/raw_html/sample_glowclinic.html").read_text(encoding="utf-8")
    offer = OfferExtractor().extract(html=html)

    assert offer.price == "9900 ₸"
    assert "Записаться" in offer.cta_buttons
    assert offer.urgency_triggers
