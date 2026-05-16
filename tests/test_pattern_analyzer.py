from app.analysis.pattern_analyzer import OfferPatternAnalyzer


def test_pattern_analyzer_returns_cta_and_section_patterns() -> None:
    records = [
        {
            "niche": "SaaS",
            "url": "https://example.com/a",
            "headline": "Start Faster With Automated Sales Follow Up",
            "price": "$49",
            "discount": None,
            "cta_buttons": ["Start Free Trial"],
            "bonuses": [],
            "guarantees": ["14-day guarantee"],
            "pain_points": ["wasting time"],
            "benefits": ["save time"],
            "urgency_triggers": [],
            "scarcity_triggers": [],
            "lead_magnets": [],
            "social_proof": [],
            "page_sections": ["Hero", "Features", "Pricing", "CTA"],
        },
        {
            "niche": "SaaS",
            "url": "https://example.com/b",
            "headline": "Start Faster Without Manual Follow Up",
            "price": "$49",
            "discount": None,
            "cta_buttons": ["Start Free Trial"],
            "bonuses": [],
            "guarantees": ["14-day guarantee"],
            "pain_points": ["wasting time"],
            "benefits": ["save time"],
            "urgency_triggers": [],
            "scarcity_triggers": [],
            "lead_magnets": [],
            "social_proof": [],
            "page_sections": ["Hero", "Features", "Pricing", "CTA"],
        },
    ]

    patterns = OfferPatternAnalyzer().analyze(records)
    cta_patterns = [pattern for pattern in patterns if pattern.pattern_type == "cta"]
    section_patterns = [pattern for pattern in patterns if pattern.pattern_type == "section_order"]

    assert cta_patterns[0].pattern_value == "Start Free Trial"
    assert cta_patterns[0].frequency == 2
    assert section_patterns[0].frequency == 2
