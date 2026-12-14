"""Tests for IDP field validation and confidence review helpers."""

from tablerag.idp import review_low_confidence, validate_patterns, validate_required


def test_validate_required_accepts_non_empty_values():
    record = {"invoice_id": "INV-1042", "amount": "1250.00"}
    results = validate_required(record, ("invoice_id", "amount"))
    assert all(result.valid for result in results)


def test_validate_required_rejects_missing_and_empty_values():
    record = {"invoice_id": "", "amount": None}
    results = validate_required(record, ("invoice_id", "amount"))
    assert all(not result.valid for result in results)
    assert all(result.message == "Required field is missing" for result in results)


def test_validate_patterns_accepts_matching_values():
    record = {"invoice_id": "INV-1042", "currency": "USD"}
    results = validate_patterns(record, {"invoice_id": r"INV-\d+", "currency": r"[A-Z]{3}"})
    assert all(result.valid for result in results)


def test_validate_patterns_rejects_invalid_values():
    results = validate_patterns({"invoice_id": "1042"}, {"invoice_id": r"INV-\d+"})
    assert len(results) == 1
    assert not results[0].valid
    assert results[0].message == "Value does not match expected format"


def test_review_low_confidence_returns_only_low_confidence_fields():
    review = review_low_confidence(
        {"invoice_id": 0.95, "amount": 0.62, "vendor": 0.74},
        threshold=0.75,
    )
    assert [item.target_id for item in review] == ["amount", "vendor"]
    assert all(item.reason == "low extraction confidence" for item in review)
    assert all(item.meta["threshold"] == 0.75 for item in review)
