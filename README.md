# 🚗 DriveEasy Rentals — Invoice & Form Extraction Service

An AI-powered document extraction service built for **DriveEasy Rentals**. It generates deterministic synthetic supplier invoices and customer rental forms (`.pdf` and `.txt`), extracts structured data using **Groq (`openai/gpt-oss-20b`)**, enforces a strict Draft 2020-12 JSON Schema, evaluates extraction accuracy against ground truth, validates resilience against adversarial inputs, and runs both locally via a one-command script and live on **Vercel**.

* **🌐 Live Deployment:** [https://driveeasy-rentals.vercel.app/](https://driveeasy-rentals.vercel.app/)

> **⚠️ Sample Data Disclaimer:** All sample documents (`data/raw_docs/`) and ground-truth JSON records (`data/ground_truth/`) in this repository are **100% synthetic, computer-generated sample data** created using `Faker` and `ReportLab` for development and testing purposes. They do not represent real customers, suppliers, vehicles, or actual financial transactions.

## 🚀 Key Features

* **🗂️ Deterministic Synthetic Dataset (`src/generate_data.py`, `data/raw_docs/`):** Generates `50` realistic DriveEasy Rentals documents (`25` `.txt` + `25` `.pdf`) using a fixed seed (`SEED = 42`), covering both **supplier invoices** (`INV-2026-xxxx`) and **customer rental agreements** (`RNT-2026-xxxx`) with intentional messy spacing, varied date formats (`YYYY-MM-DD`, `MM/DD/YYYY`, `Mon DD, YYYY`), and optional fields.
* **🏷️ Matching Ground-Truth Labels (`data/ground_truth/`):** Produces a clean, normalized JSON ground-truth file (`doc_001.json` through `doc_050.json`) paired 1-to-1 with every generated document.
* **📐 Strict JSON Schema Enforcement (`schemas/extraction_schema.json`, `src/validate_gt.py`):** Defines a unified Draft 2020-12 JSON Schema (`additionalProperties: false`) and validates all `50` ground-truth records as well as live LLM outputs.
* **🤖 Structured LLM Extraction Engine (`src/extractor.py`):** Reads `.txt` and `.pdf` documents (`pypdf`), enforces input size/type guards (`MAX_TEXT_CHARS = 25000`), applies a few-shot structured prompt with `temperature=0.0` and JSON object mode via **Groq (`openai/gpt-oss-20b`)**, normalizes dates/numbers, and validates responses against `schemas/extraction_schema.json`.
* **🛡️ Graceful Error Handling & Adversarial Resilience (`tests/test_adversarial.py`, `docs/security_quality_review.md`):** Catches prompt injections, oversized files, unsupported formats, corrupt PDFs, odd Unicode characters, and malformed model outputs without crashing.
* **🌐 Interactive Flask Web App, REST API & Vercel Deployment (`app.py`, `templates/index.html`, `vercel.json`):** Provides a bright, drag-and-drop web UI, `POST /api/extract` endpoint, and `GET /health` check deployed live at [https://driveeasy-rentals.vercel.app/](https://driveeasy-rentals.vercel.app/).
* **📊 Batch Accuracy Evaluation, ADR & Cost Estimation (`src/evaluate.py`, `reports/accuracy_report.md`, `docs/`):** Scores all `50` sample documents against ground truth (`100.00%` accuracy), documents architecture trade-offs (`ADR-001`), and estimates token usage and monthly API costs (`docs/cost_estimation_report.md`).

## 🛠️ Tech Stack

* **Language:** Python 3.10+
* **LLM Inference:** Groq API (`openai/gpt-oss-20b` via `groq` SDK)
* **Web Framework & Hosting:** Flask (`app.py`, `templates/index.html`), Vercel (`vercel.json`)
* **Document Parsing & Generation:** `pypdf`, `Faker`, `ReportLab`
* **Data Analysis, Testing & Schema Validation:** `pandas`, `pytest`, `jsonschema` (Draft 2020-12), `python-dotenv`

## ⚙️ Prerequisites

* [Python 3.10+](https://www.python.org/downloads/)
* [Git](https://git-scm.com/)
* A free [Groq API Key](https://console.groq.com/)

## 📥 Installation & Repeatable Deployment (Task 5)

### Option A: One-Command Local Startup (Windows PowerShell)

1. Clone the repository and configure `.env` (copy `.env.example` to `.env` and add your `GROQ_API_KEY`):
   ```powershell
   git clone https://github.com/mani-swe/DriveEasy-Rentals.git
   cd DriveEasy-Rentals
   Copy-Item .env.example .env
   ```
2. Install dependencies inside `.venv`:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```
3. Launch the service with the one-command startup script:
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\scripts\start_local.ps1
   ```
   Open **`http://127.0.0.1:5000`** in your browser (or check **`http://127.0.0.1:5000/health`**).

### Option B: Repeatable Cloud Deployment on Vercel

1. Fork or push this repository (`https://github.com/mani-swe/DriveEasy-Rentals.git`) to GitHub.
2. Import the repository into [Vercel](https://vercel.com/new) (Vercel detects `app.py` and applies `vercel.json` with `maxDuration: 60`).
3. In **Vercel Project Settings -> Environment Variables**, add:
   * `GROQ_API_KEY` = `gsk_your_api_key_here`
   * `GROQ_MODEL` = `openai/gpt-oss-20b`
4. Trigger a deploy. Once complete, verify the live deployment at **`https://driveeasy-rentals.vercel.app/`** and its health check at **`https://driveeasy-rentals.vercel.app/health`**.

## ▶️ How to Run & Verify All Pipeline Steps

### 1. Generate & Validate the Synthetic Dataset (Task 1)

```powershell
python src/generate_data.py
python src/validate_gt.py
```

### 2. Launch the Extraction Web Service (Task 2 & Task 5)

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\start_local.ps1
```

Upload any `.txt` or `.pdf` invoice/rental form (e.g., from `data/raw_docs/`) and click **Extract JSON**.

### 3. Run Accuracy Evaluation (Task 3)

```powershell
python -m src.evaluate
```

Evaluates all `50` sample documents against `data/ground_truth/` and writes [reports/accuracy_report.md](reports/accuracy_report.md) and `reports/eval_details.json`.

### 4. Run Adversarial & Security Test Suite (Task 4)

```powershell
python -m pytest -v
```

Runs all `7` adversarial test cases in `tests/test_adversarial.py`.

## 📊 Accuracy Results & Architecture Decision (Task 3)

In our evaluation across all `50` generated sample documents (`25` `.txt` and `25` `.pdf`) using `openai/gpt-oss-20b`:

* **Documents Succeeded:** `50 / 50` (`0` failed)
* **Overall Field Accuracy:** **`100.00%`** (`600 / 600` field checks matched)
* **Full-Document Exact Match:** **`100.00%`** (`50 / 50` documents matched 100% of fields)

| Field | Correct | Total | Accuracy (%) |
| :--- | :--- | :--- | :--- |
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

* **Full Report:** [reports/accuracy_report.md](reports/accuracy_report.md)
* **Architecture Decision Record:** [ADR-001: Single-Pass Structured JSON Extraction with Groq (`openai/gpt-oss-20b`)](docs/adr-001-extraction-approach.md)

## 🔒 Security & Quality Review (Task 4)

The extractor was tested against `7` adversarial scenarios in `tests/test_adversarial.py` (`7/7` passing):

* **Prompt Injection:** Embedded instructions attempting to override `party_name` or `total` are isolated by explicit system-prompt boundaries and strict schema validation.
* **Oversized Inputs:** Blocked at `5 MB` HTTP upload cap and `25,000` extracted characters (`DOCUMENT_TOO_LARGE`) prior to calling the LLM.
* **Corrupt / Unsupported Files:** Wrong extensions (`UNSUPPORTED_FORMAT`) and broken PDF binary streams (`DOCUMENT_READ_ERROR`) fail gracefully without stack traces.
* **Odd Characters & Malformed Outputs:** Unicode names/symbols are preserved safely, while invalid JSON (`MALFORMED_MODEL_OUTPUT`) or wrong types (`SCHEMA_VALIDATION_FAILED`) are rejected.
* **Full Security Review:** [docs/security_quality_review.md](docs/security_quality_review.md)

## 💰 Token Usage & Cost Estimation (Task 5)

Using `openai/gpt-oss-20b` via Groq (`~$0.075` / 1M input tokens, `~$0.30` / 1M output tokens; verify live console pricing) with an average of `~1,000` input tokens and `~300` output tokens per document (`~$0.000165` per document):

| Monthly Volume | Input Tokens | Output Tokens | Estimated Monthly LLM Cost |
| :--- | :--- | :--- | :--- |
| **1,000 docs / month** | 1,000,000 | 300,000 | **~$0.17 / month** |
| **10,000 docs / month** | 10,000,000 | 3,000,000 | **~$1.65 / month** |
| **100,000 docs / month** | 100,000,000 | 30,000,000 | **~$16.50 / month** |

* **Full Cost Report:** [docs/cost_estimation_report.md](docs/cost_estimation_report.md)

## 🛡️ Handled Error Cases

The extraction service (`src/extractor.py` & `POST /api/extract`) handles invalid inputs and model failures gracefully without crashing:

| Error Code | Trigger Condition | HTTP Status | Behavior |
| :--- | :--- | :--- | :--- |
| `NO_INPUT` | Form submitted with no file attached | `400` | Returns structured JSON error prompting for `.txt` or `.pdf` |
| `UNSUPPORTED_FORMAT` | File extension other than `.txt` or `.pdf` | `422` | Rejects file before calling the LLM |
| `EMPTY_DOCUMENT` | Blank `.txt` or `.pdf` with no extractable text | `422` | Detects empty content and stops early |
| `DOCUMENT_TOO_LARGE` | Extracted text exceeds `25,000` characters | `422` | Prevents token bloat and oversized LLM requests |
| `DOCUMENT_READ_ERROR` | Corrupted or unreadable PDF/text file | `422` | Catches parser exception cleanly |
| `MISSING_API_KEY` | `GROQ_API_KEY` missing from environment/`.env` | `422` | Returns clear configuration error |
| `LLM_API_ERROR` | Network timeout, rate limit, or Groq API failure | `422` | Catches API exception cleanly |
| `MALFORMED_MODEL_OUTPUT` | Model returns non-JSON or non-object output | `422` | Blocks invalid text from passing through |
| `SCHEMA_VALIDATION_FAILED` | Extracted JSON violates `extraction_schema.json` | `422` | Reports exact failing field paths and messages |

## 📚 Extraction JSON Schema Specification (`schemas/extraction_schema.json`)

| Field | Type | Required | Description | Example |
| :--- | :--- | :--- | :--- | :--- |
| `doc_id` | `string` | ✅ | Document identifier without extension | `"doc_001"` |
| `doc_type` | `string` (enum) | ✅ | `"invoice"` or `"rental_form"` | `"rental_form"` |
| `source_format` | `string` (enum) | ✅ | Source file type (`"pdf"` or `"txt"`) | `"pdf"` |
| `document_number` | `string` | ✅ | Supplier invoice ID or rental agreement ID | `"RNT-2026-5002"` |
| `issue_date` | `string \| null` | ✅ | Normalized ISO issue date (`YYYY-MM-DD`) | `"2026-08-12"` |
| `pickup_date` | `string \| null` | ✅ | Normalized ISO pickup date (`YYYY-MM-DD`) | `"2026-08-15"` |
| `return_date` | `string \| null` | ✅ | Normalized ISO return date (`YYYY-MM-DD`) | `"2026-08-19"` |
| `party_name` | `string` | ✅ | Supplier company name or customer full name | `"Sarah Jenkins"` |
| `vehicle` | `object \| null` | ✅ | Nested `{make, model, year, license_plate}` or `null` | `{"make": "Toyota", ...}` |
| `line_items` | `array[object]` | ✅ | List of `{description, quantity, unit_price, amount}` | `[{"description": ...}]` |
| `subtotal` | `number \| null` | ✅ | Pre-tax sum of line items | `260.0` |
| `tax` | `number \| null` | ✅ | Sales or rental tax amount (`null` if omitted) | `26.0` |
| `total` | `number` | ✅ | Final payable total | `286.0` |
| `currency` | `string` (enum) | ✅ | Three-letter ISO currency code | `"USD"` |

## 📁 Project Structure

```
DriveEasy-Rentals/
├── README.md                          # Setup, Vercel/local deployment, schema, accuracy, ADR, security & cost
├── requirements.txt                   # Python dependencies
├── vercel.json                        # Vercel serverless function configuration
├── .env                               # Local environment variables (gitignored)
├── .env.example                       # Template for required environment variables
├── .gitignore                         # Excludes .env, .venv, and cache artifacts
├── .gitattributes                     # Marks .pdf files as binary for Git
├── app.py                             # Flask web server, /health & POST /api/extract endpoints
├── scripts/
│   └── start_local.ps1                # One-command local startup script
├── templates/
│   └── index.html                     # Drag-and-drop web UI for document extraction
├── schemas/
│   └── extraction_schema.json         # Draft 2020-12 JSON Schema for extracted documents
├── docs/
│   ├── adr-001-extraction-approach.md # Architecture Decision Record (Task 3)
│   ├── security_quality_review.md     # Adversarial test results, fixes & limitations (Task 4)
│   └── cost_estimation_report.md      # Token usage & monthly API cost report (Task 5)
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