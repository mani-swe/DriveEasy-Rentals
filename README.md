# 🚗 DriveEasy Rentals — Invoice & Form Extraction Service

An AI-powered document extraction service built for **DriveEasy Rentals**. It generates deterministic synthetic supplier invoices and customer rental forms (`.pdf` and `.txt`), extracts structured data using **Groq (`openai/gpt-oss-20b`)**, enforces a strict Draft 2020-12 JSON Schema, evaluates extraction accuracy against ground truth, validates resilience against adversarial inputs, and serves results through a modern **Flask web interface** and REST API.

> **⚠️ Sample Data Disclaimer:** All sample documents (`data/raw_docs/`) and ground-truth JSON records (`data/ground_truth/`) in this repository are **100% synthetic, computer-generated sample data** created using `Faker` and `ReportLab` for development and testing purposes. They do not represent real customers, suppliers, vehicles, or actual financial transactions.

---

## 🚀 Key Features

- **🗂️ Deterministic Synthetic Dataset (`src/generate_data.py`, `data/raw_docs/`):** Generates `50` realistic DriveEasy Rentals documents (`25` `.txt` + `25` `.pdf`) using a fixed seed (`SEED = 42`), covering both **supplier invoices** (`INV-2026-xxxx`) and **customer rental agreements** (`RNT-2026-xxxx`) with intentional messy spacing, varied date formats (`YYYY-MM-DD`, `MM/DD/YYYY`, `Mon DD, YYYY`), and optional fields.
- **🏷️ Matching Ground-Truth Labels (`data/ground_truth/`):** Produces a clean, normalized JSON ground-truth file (`doc_001.json` through `doc_050.json`) paired 1-to-1 with every generated document.
- **📐 Strict JSON Schema Enforcement (`schemas/extraction_schema.json`, `src/validate_gt.py`):** Defines a unified Draft 2020-12 JSON Schema (`additionalProperties: false`) and validates all `50` ground-truth records as well as live LLM outputs.
- **🤖 Structured LLM Extraction Engine (`src/extractor.py`):** Reads `.txt` and `.pdf` documents (`pypdf`), enforces input size/type guards (`MAX_TEXT_CHARS = 25000`), applies a few-shot structured prompt with `temperature=0.0` and JSON object mode via **Groq (`openai/gpt-oss-20b`)**, normalizes dates/numbers, and validates responses against `schemas/extraction_schema.json`.
- **🛡️ Graceful Error Handling & Adversarial Resilience (`tests/test_adversarial.py`, `docs/security_quality_review.md`):** Catches prompt injections, oversized files, unsupported formats, corrupt PDFs, odd Unicode characters, and malformed model outputs without crashing.
- **🌐 Interactive Flask Web App & API (`app.py`, `templates/index.html`):** Provides a bright, drag-and-drop web UI and `POST /api/extract` endpoint to upload `.txt` or `.pdf` files and inspect schema-validated JSON output.
- **📊 Batch Accuracy Evaluation & ADR (`src/evaluate.py`, `reports/accuracy_report.md`, `docs/adr-001-extraction-approach.md`):** Runs the extractor across all `50` sample documents, scores every field against ground truth using `pandas`, saves the accuracy report, and documents the architecture trade-off decision.

---

## 🛠️ Tech Stack

- **Language:** Python 3.10+
- **LLM Inference:** Groq API (`openai/gpt-oss-20b` via `groq` SDK)
- **Web Framework:** Flask (`app.py`, `templates/index.html`)
- **Document Parsing & Generation:** `pypdf`, `Faker`, `ReportLab`
- **Data Analysis, Testing & Schema Validation:** `pandas`, `pytest`, `jsonschema` (Draft 2020-12), `python-dotenv`

---

## ⚙️ Prerequisites

- [Python 3.10+](https://www.python.org/downloads/)
- [Git](https://git-scm.com/)
- A free [Groq API Key](https://console.groq.com/)

---

## 📥 Installation & Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/mani-swe/DriveEasy-Rentals.git
cd DriveEasy-Rentals
```

### 2. Create & Activate a Virtual Environment

- **Windows (PowerShell):**

  ```powershell
  Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
  python -m venv .venv
  .\.venv\Scripts\Activate.ps1
  ```

- **macOS / Linux:**

  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  ```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy `.env.example` to `.env` (`.env` is gitignored so secrets are never committed) and add your Groq API key:

```env
GROQ_API_KEY=gsk_your_api_key_here
GROQ_MODEL=openai/gpt-oss-20b
```

---

## ▶️ How to Run & Verify

### 1. Generate & Validate the Synthetic Dataset (Task 1)

```bash
python src/generate_data.py
python src/validate_gt.py
```

### 2. Launch the Extraction Web Service (Task 2)

```bash
python app.py
```

Open **`http://127.0.0.1:5000`** in your browser, upload any `.txt` or `.pdf` invoice/rental form (e.g., from `data/raw_docs/`), and click **Extract JSON**.

### 3. Run Accuracy Evaluation (Task 3)

```bash
python -m src.evaluate
```

This evaluates all `50` sample documents against `data/ground_truth/` and writes:
- [Accuracy Report](reports/accuracy_report.md)
- Detailed per-document JSON log (`reports/eval_details.json`)

### 4. Run Adversarial & Security Test Suite (Task 4)

```bash
python -m pytest -v
```

Runs all `7` adversarial test cases in `tests/test_adversarial.py` covering prompt injection, oversized text inputs, unsupported extensions, corrupt PDFs, odd Unicode characters, malformed model outputs, and schema violations.

---

## 📊 Accuracy Results & Architecture Decision (Task 3)

In our evaluation across all `50` generated sample documents (`25` `.txt` and `25` `.pdf`) using `openai/gpt-oss-20b`:

- **Documents Succeeded:** `50 / 50` (`0` failed)
- **Overall Field Accuracy:** **`100.00%`** (`600 / 600` field checks matched)
- **Full-Document Exact Match:** **`100.00%`** (`50 / 50` documents matched 100% of fields)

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

- **Full Report:** [reports/accuracy_report.md](reports/accuracy_report.md)
- **Architecture Decision Record:** [ADR-001: Single-Pass Structured JSON Extraction with Groq (`openai/gpt-oss-20b`)](docs/adr-001-extraction-approach.md) — compares single-pass JSON extraction with schema validation against a multi-pass/field-by-field extraction pipeline, detailing trade-offs and justifying the chosen approach based on our measured sample-set results.

---

## 🔒 Security & Quality Review (Task 4)

The extractor was tested against `7` adversarial scenarios in `tests/test_adversarial.py` (`7/7` passing):

- **Prompt Injection:** Embedded instructions attempting to override `party_name` or `total` are isolated by explicit system-prompt boundaries and strict schema validation.
- **Oversized Inputs:** Blocked at `5 MB` HTTP upload cap and `25,000` extracted characters (`DOCUMENT_TOO_LARGE`) prior to calling the LLM.
- **Corrupt / Unsupported Files:** Wrong extensions (`UNSUPPORTED_FORMAT`) and broken PDF binary streams (`DOCUMENT_READ_ERROR`) fail gracefully without stack traces.
- **Odd Characters & Malformed Outputs:** Unicode names/symbols are preserved safely, while invalid JSON (`MALFORMED_MODEL_OUTPUT`) or wrong types (`SCHEMA_VALIDATION_FAILED`) are rejected.
- **Full Security Review:** [docs/security_quality_review.md](docs/security_quality_review.md) (includes all risks, applied fixes, and remaining limitations such as OCR-less image PDFs and semantic prompt manipulation).

---

## 🛡️ Handled Error Cases

The extraction service (`src/extractor.py` & `POST /api/extract`) handles invalid inputs and model failures gracefully without crashing:

| Error Code | Trigger Condition | HTTP Status | Behavior |
| :--- | :--- | :---: | :--- |
| `NO_INPUT` | Form submitted with no file attached | `400` | Returns structured JSON error prompting for `.txt` or `.pdf` |
| `UNSUPPORTED_FORMAT` | File extension other than `.txt` or `.pdf` | `422` | Rejects file before calling the LLM |
| `EMPTY_DOCUMENT` | Blank `.txt` or `.pdf` with no extractable text | `422` | Detects empty content and stops early |
| `DOCUMENT_TOO_LARGE` | Extracted text exceeds `25,000` characters | `422` | Prevents token bloat and oversized LLM requests |
| `DOCUMENT_READ_ERROR` | Corrupted or unreadable PDF/text file | `422` | Catches parser exception cleanly |
| `MISSING_API_KEY` | `GROQ_API_KEY` missing from environment/`.env` | `422` | Returns clear configuration error |
| `LLM_API_ERROR` | Network timeout, rate limit, or Groq API failure | `422` | Catches API exception cleanly |
| `MALFORMED_MODEL_OUTPUT` | Model returns non-JSON or non-object output | `422` | Blocks invalid text from passing through |
| `SCHEMA_VALIDATION_FAILED` | Extracted JSON violates `extraction_schema.json` | `422` | Reports exact failing field paths and messages |

---

## 📚 Extraction JSON Schema Specification (`schemas/extraction_schema.json`)

| Field | Type | Required | Description | Example |
| :--- | :--- | :---: | :--- | :--- |
| `doc_id` | `string` | ✅ | Document identifier without extension | `"doc_001"` |
| `doc_type` | `string` (enum) | ✅ | `"invoice"` or `"rental_form"` | `"rental_form"` |
| `source_format` | `string` (enum) | ✅ | Source file type (`"pdf"` or `"txt"`) | `"pdf"` |
| `document_number` | `string` | ✅ | Supplier invoice ID or rental agreement ID | `"RNT-2026-5002"` |
| `issue_date` | `string \| null` | ✅ | Normalized ISO issue date (`YYYY-MM-DD`) | `"2026-09-14"` |
| `pickup_date` | `string \| null` | ✅ | Normalized ISO pickup date (`YYYY-MM-DD`) | `"2026-09-15"` |
| `return_date` | `string \| null` | ✅ | Normalized ISO return date (`YYYY-MM-DD`) | `"2026-09-18"` |
| `party_name` | `string` | ✅ | Supplier company name or customer full name | `"Sarah Jenkins"` |
| `vehicle` | `object \| null` | ✅ | Nested `{make, model, year, license_plate}` or `null` | `{"make": "Toyota", ...}` |
| `line_items` | `array[object]` | ✅ | List of `{description, quantity, unit_price, amount}` | `[{"description": ...}]` |
| `subtotal` | `number \| null` | ✅ | Pre-tax sum of line items | `260.0` |
| `tax` | `number \| null` | ✅ | Sales or rental tax amount (`null` if omitted) | `26.0` |
| `total` | `number` | ✅ | Final payable total | `286.0` |
| `currency` | `string` (enum) | ✅ | Three-letter ISO currency code | `"USD"` |

---

## 📁 Project Structure

```text
DriveEasy-Rentals/
├── README.md                          # Setup guide, schema spec, error handling, accuracy, ADR & security
├── requirements.txt                   # Python dependencies
├── .env                               # Local environment variables (gitignored)
├── .env.example                       # Template for required environment variables
├── .gitignore                         # Excludes .env, .venv, and cache artifacts
├── .gitattributes                     # Marks .pdf files as binary for Git
├── app.py                             # Flask web server & POST /api/extract endpoint
├── templates/
│   └── index.html                     # Drag-and-drop web UI for document extraction
├── schemas/
│   └── extraction_schema.json         # Draft 2020-12 JSON Schema for extracted documents
├── docs/
│   ├── adr-001-extraction-approach.md # Architecture Decision Record (Task 3)
│   └── security_quality_review.md     # Adversarial test results, fixes & limitations (Task 4)
├── reports/
│   ├── accuracy_report.md             # Per-field and overall accuracy summary (Task 3)
│   └── eval_details.json              # Per-document evaluation records (Task 3)
├── data/
│   ├── raw_docs/                      # 50 generated sample documents (25 .txt + 25 .pdf)
│   └── ground_truth/                  # 50 matching ground-truth JSON files
├── src/
│   ├── __init__.py
│   ├── generate_data.py               # Deterministic synthetic document & label generator
│   ├── validate_gt.py                 # Ground-truth JSON Schema validation script
│   ├── extractor.py                   # Core PDF/TXT reader, Groq LLM extractor & validator
│   └── evaluate.py                    # Batch accuracy evaluation & report generator
└── tests/
    └── test_adversarial.py            # 7 adversarial & edge-case pytest tests (Task 4)
```