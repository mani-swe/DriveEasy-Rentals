# ADR-001: Single-Pass Structured JSON Extraction with Groq (`openai/gpt-oss-20b`)

- **Status:** Accepted
- **Date:** 2026-12-12
- **Context:** Task 3 evaluation across 50 DriveEasy Rentals sample documents (25 `.txt` invoices/forms, 25 `.pdf` invoices/forms) against ground-truth JSON[cite: 2, 4].

## Options Considered

### Option A: Single-Pass JSON Extraction via Groq API (`openai/gpt-oss-20b`) + Schema Validation

- **How it works:** Extracts all schema fields (`doc_type`, `document_number`, dates, `party_name`, `vehicle`, `line_items`, `subtotal`, `tax`, `total`, `currency`) in one structured LLM call (`temperature=0.0`, `response_format={"type": "json_object"}`), followed by deterministic `jsonschema` validation and `ExtractionError` handling.
- **Pros:**
  - Fast latency and simple single-call pipeline.
  - Achieved **100.00% overall field accuracy** and **100.00% full-document exact match** across all 50/50 sample documents in our evaluation run.
  - Easy to deploy on lightweight hosting without running heavy local weights on the web server.
- **Cons:**
  - Relies on an external API (`GROQ_API_KEY`) and network availability.
  - A single call handles all fields at once, so complex or heavily corrupted real-world scans could still fail validation on a field.

### Option B: Multi-Pass / Field-by-Field Extraction Pipeline

- **How it works:** Runs separate LLM calls per field or group of fields (e.g., header/dates first, vehicle second, line items/totals third), then merges the results.
- **Pros:**
  - Isolates failures to individual fields and allows targeted retries on specific missing attributes.
- **Cons:**
  - Multiplies API calls per document (higher latency, higher rate-limit exposure on free tiers, and more cost/token overhead).
  - Adds merging complexity and risk of inconsistent values across separate calls (for example, line items not matching totals).

## Decision

We choose **Option A (Single-Pass JSON Extraction via Groq `openai/gpt-oss-20b` with strict `jsonschema` validation)**.

## Justification & Trade-Off

On the 50-document DriveEasy sample set, Option A already reached **100.00% field accuracy** (`50/50` documents succeeded) in a single pass, making multi-call field-by-field extraction unnecessary overhead at this stage. The main trade-off is external API dependency and single-pass error coupling, which we mitigate through strict schema validation, clear error codes (`ExtractionError`), and upcoming adversarial/security testing in Task 4[cite: 3, 5].
