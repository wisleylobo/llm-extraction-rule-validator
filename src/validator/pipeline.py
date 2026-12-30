from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
import json
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError


class LineItem(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    description: str = Field(min_length=1)
    amount: Decimal = Field(gt=Decimal("0.00"))


class ExtractedDocument(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    document_id: str = Field(min_length=3)
    issue_date: date
    due_date: date
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    total_amount: Decimal = Field(gt=Decimal("0.00"))
    items: list[LineItem] = Field(min_length=1)


@dataclass(frozen=True)
class ValidationResult:
    status: Literal["APPROVED", "REVIEW_QUEUE"]
    document: ExtractedDocument | None
    reasons: tuple[str, ...]


def validate_extraction(raw_llm_output: str) -> ValidationResult:
    try:
        payload = json.loads(raw_llm_output)
        doc = ExtractedDocument.model_validate(payload)
    except (json.JSONDecodeError, ValidationError) as exc:
        return ValidationResult(
            status="REVIEW_QUEUE",
            document=None,
            reasons=(f"schema_error: {type(exc).__name__}",),
        )

    reasons: list[str] = []

    items_sum = sum((item.amount for item in doc.items), Decimal("0.00"))
    if items_sum != doc.total_amount:
        reasons.append(f"total_mismatch: sum={items_sum} declared={doc.total_amount}")

    if doc.due_date < doc.issue_date:
        reasons.append("date_order_invalid: due_date precedes issue_date")

    if reasons:
        return ValidationResult(
            status="REVIEW_QUEUE",
            document=doc,
            reasons=tuple(reasons),
        )

    return ValidationResult(status="APPROVED", document=doc, reasons=())
