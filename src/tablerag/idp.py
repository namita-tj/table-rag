"""IDP validation and human-review helpers."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping

from tablerag.idp_types import ReviewItem, ValidationResult


def validate_required(
    record: Mapping[str, object],
    required_fields: Iterable[str],
) -> list[ValidationResult]:
    """Validate that required fields contain a non-empty value."""
    results: list[ValidationResult] = []
    for field_name in required_fields:
        value = record.get(field_name)
        valid = value is not None and str(value).strip() != ""
        results.append(
            ValidationResult(
                field=field_name,
                valid=valid,
                message="" if valid else "Required field is missing",
            )
        )
    return results


def validate_patterns(
    record: Mapping[str, object],
    patterns: Mapping[str, str],
) -> list[ValidationResult]:
    """Validate field values against regular-expression patterns."""
    results: list[ValidationResult] = []
    for field_name, pattern in patterns.items():
        value = record.get(field_name)
        valid = value is not None and re.fullmatch(pattern, str(value).strip()) is not None
        results.append(
            ValidationResult(
                field=field_name,
                valid=valid,
                message="" if valid else "Value does not match expected format",
            )
        )
    return results


def review_low_confidence(
    confidences: Mapping[str, float],
    threshold: float = 0.75,
) -> list[ReviewItem]:
    """Return fields below a confidence threshold for human review."""
    return [
        ReviewItem(
            target_id=field_name,
            reason="low extraction confidence",
            confidence=confidence,
            meta={"threshold": threshold},
        )
        for field_name, confidence in confidences.items()
        if confidence < threshold
    ]
