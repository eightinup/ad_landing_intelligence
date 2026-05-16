from app.extraction.price_extractor import extract_price_candidates, extract_prices


def test_extracts_currency_prices_and_discount() -> None:
    result = extract_prices("Today only $497 instead of old price $997. Save 50% before Friday.")

    assert result.price == "$497"
    assert result.old_price == "$997"
    assert result.discount == "Save 50%"


def test_supports_symbol_after_amount_and_currency_codes() -> None:
    candidates = extract_price_candidates("Plans: 49 USD, 9900 ₸, 19 900 KZT, and 49€.")

    assert "49 USD" in candidates
    assert "9900 ₸" in candidates
    assert "19 900 KZT" in candidates
    assert "49€" in candidates


def test_contextual_price_without_currency() -> None:
    result = extract_prices("Стоимость курса сегодня всего 19900, дедлайн завтра.")

    assert result.price == "19900"
