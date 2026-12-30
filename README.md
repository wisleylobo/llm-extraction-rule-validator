# llm-extraction-rule-validator

Deterministic validation layer in **Python 3.12** placed between raw LLM JSON extraction and persistence.

```text
Raw LLM JSON output
  │
  ▼
Strict schema validation (extra fields rejected, exact Decimal amounts)
  │
  ▼
Business rules (line-item sum == total, due_date >= issue_date, doc ID)
  ├── valid   ──► status = "APPROVED"     (safe to persist)
  └── invalid ──► status = "REVIEW_QUEUE" (with machine-readable reasons)
```

## Run locally

```bash
pip install -e ".[dev]"
pytest
```
