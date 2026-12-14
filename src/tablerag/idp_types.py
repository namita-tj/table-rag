"""Additional evidence and confidence models for IDP ingestion."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class CellEvidence:
    """Evidence for one extracted table cell."""

    text: str
    page: int
    confidence: float = 1.0
    bbox: tuple[float, float, float, float] | None = None
    source: str = "pdf-text"


@dataclass
class ValidationResult:
    """Result of a configurable field validation rule."""

    field: str
    valid: bool
    message: str = ""


@dataclass
class ReviewItem:
    """A row or table that should be checked by a person."""

    target_id: str
    reason: str
    confidence: float
    meta: dict[str, Any] = field(default_factory=dict)
