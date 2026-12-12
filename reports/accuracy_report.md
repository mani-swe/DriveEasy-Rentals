# DriveEasy Rentals — Extraction Accuracy Report

- **Model:** `openai/gpt-oss-20b`
- **Evaluated Documents:** `50` (`50` succeeded, `0` failed)
- **Overall Field Accuracy:** **100.00%** (`600/600` field checks matched)
- **Full-Document Exact Match:** **100.00%** (`50/50` documents had 100% of fields matching)

## Per-Field Accuracy

| Field | Correct | Total | Accuracy (%) |
| :--- | ---: | ---: | ---: |
| `doc_type` | 50 | 50 | 100.00% |
| `document_number` | 50 | 50 | 100.00% |
| `issue_date` | 50 | 50 | 100.00% |
| `pickup_date` | 50 | 50 | 100.00% |
| `return_date` | 50 | 50 | 100.00% |
| `party_name` | 50 | 50 | 100.00% |
| `vehicle` | 50 | 50 | 100.00% |
| `line_items` | 50 | 50 | 100.00% |
| `subtotal` | 50 | 50 | 100.00% |
| `tax` | 50 | 50 | 100.00% |
| `total` | 50 | 50 | 100.00% |
| `currency` | 50 | 50 | 100.00% |

## Notes on Scoring & Limitations

- String comparisons normalize casing and extra whitespace; date fields expect normalized `YYYY-MM-DD` values.
- Numeric amounts (`subtotal`, `tax`, `total`) allow a `0.02` floating-point tolerance.
- Any document where extraction raised an `ExtractionError` counts as `False` across fields so error resilience is reflected honestly.
