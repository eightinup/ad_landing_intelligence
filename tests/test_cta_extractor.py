from app.extraction.cta_extractor import classify_cta, extract_cta_candidates


def test_extracts_ctas_from_buttons_links_and_text() -> None:
    ctas = extract_cta_candidates(
        buttons=["Enroll Now", "Ignore"],
        links=["получить доступ"],
        visible_text="Start Free Trial today. Learn More about the system.",
    )

    assert "Enroll Now" in ctas
    assert "получить доступ" in ctas
    assert "Start Free Trial today. Learn More about the system." in ctas


def test_classifies_common_cta_categories() -> None:
    assert classify_cta("Book a Call") == "book call"
    assert classify_cta("Download Now") == "download"
    assert classify_cta("купить") == "buy now"
