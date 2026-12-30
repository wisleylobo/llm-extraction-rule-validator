import json
from decimal import Decimal

from validator import validate_extraction


def test_approves_consistent_extraction():
    raw = json.dumps(
        {
            "document_id": "INV-2026-001",
            "issue_date": "2026-12-01",
            "due_date": "2026-12-15",
            "currency": "USD",
            "total_amount": "150.00",
            "items": [
                {"description": "API hosting", "amount": "100.00"},
                {"description": "Backup storage", "amount": "50.00"},
            ],
        }
    )

    result = validate_extraction(raw)
    assert result.status == "APPROVED"
    assert result.document is not None
    assert result.document.total_amount == Decimal("150.00")
    assert result.reasons == ()


def test_routes_mismatched_total_and_inverted_dates_to_review_queue():
    raw = json.dumps(
        {
            "document_id": "INV-2026-002",
            "issue_date": "2026-12-20",
            "due_date": "2026-12-10",
            "currency": "USD",
            "total_amount": "199.00",
            "items": [{"description": "Subscription", "amount": "149.00"}],
        }
    )

    result = validate_extraction(raw)
    assert result.status == "REVIEW_QUEUE"
    assert any(r.startswith("total_mismatch:") for r in result.reasons)
    assert "date_order_invalid: due_date precedes issue_date" in result.reasons


def test_rejects_unexpected_keys_from_model():
    raw = json.dumps(
        {
            "document_id": "INV-2026-003",
            "issue_date": "2026-12-01",
            "due_date": "2026-12-05",
            "currency": "BRL",
            "total_amount": "149.00",
            "items": [{"description": "Monthly plan", "amount": "149.00"}],
            "hallucinated_field": True,
        }
    )

    result = validate_extraction(raw)
    assert result.status == "REVIEW_QUEUE"
    assert result.document is None
    assert result.reasons == ("schema_error: ValidationError",)
