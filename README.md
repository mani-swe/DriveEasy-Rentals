# 🚗 DriveEasy Rentals — Invoice & Form Extraction Service

An AI-powered document extraction service built for **DriveEasy Rentals**. It generates deterministic synthetic supplier invoices and customer rental forms (`.pdf` and `.txt`), extracts structured data using **Groq (`openai/gpt-oss-20b`)**, enforces a strict Draft 2020-12 JSON Schema, and serves results through a modern **Flask web interface** and REST API.

> **⚠️ Sample Data Disclaimer:** All sample documents (`data/raw_docs/`) and ground-truth JSON records (`data/ground_truth/`) in this repository are **100% synthetic, computer-generated sample data** created using `Faker` and `ReportLab` for development and testing purposes. They do not represent real customers, suppliers, vehicles, or actual financial transactions.

## 🚀 Key Features

* **🗂️ Deterministic Synthetic Dataset (`src/generate_data.py`, `data/raw_docs/`):** Generates `50` realistic DriveEasy Rentals documents (`25` `.txt` + `25` `.pdf`) using a fixed seed (`SEED = 42`), covering both **supplier invoices** (`INV-2026-xxxx`) and **customer rental agreements** (`RNT-2026-xxxx`) with intentional messy spacing, varied date formats (`YYYY-MM-DD`, `MM/DD/YYYY`, `Mon DD, YYYY`), and optional fields.

* **🏷️ Matching Ground-Truth Labels (`data/ground_truth/`):** Produces a clean, normalized JSON ground-truth file (`doc_001.json` through `doc_050.json`) paired 1-to-1 with every generated document.

* **📐 Strict JSON Schema Enforcement (`schemas/extraction_schema.json`, `src/validate_gt.py`):** Defines a unified Draft 2020-12 JSON Schema (`additionalProperties: false`) and validates all `50` ground-truth records as well as live LLM outputs.

* **🤖 Structured LLM Extraction Engine (`src/extractor.py`):** Reads `.txt` and `.pdf` documents (`pypdf`), applies a few-shot structured prompt with `temperature=0.0` and JSON object mode via **Groq (`openai/gpt-oss-20b`)**, normalizes dates/numbers, and validates responses against `schemas/extraction_schema.json`.

* **🛡️ Graceful Error Handling:** Catches bad inputs and malformed model responses without crashing, returning structured JSON error payloads (`error_code` + `message`).

* **🌐 Interactive Flask Web App & API (`app.py`, `templates/index.html`):** Provides a bright, drag-and-drop web UI and `POST /api/extract` endpoint to upload `.txt` or `.pdf` files and inspect schema-validated JSON output.

## 🛠️ Tech Stack

* **Language:** Python 3.10+

* **LLM Inference:** Groq API (`openai/gpt-oss-20b` via `groq` SDK)

* **Web Framework:** Flask (`app.py`, `templates/index.html`)

* **Document Parsing & Generation:** `pypdf`, `Faker`, `ReportLab`

* **Schema Validation & Config:** `jsonschema` (Draft 2020-12), `python-dotenv`

## ⚙️ Prerequisites

* [Python 3.10+](https://www.python.org/downloads/)

* [Git](https://git-scm.com/)

* A free [Groq API Key](https://console.groq.com/)

## 📥 Installation & Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/mani-swe/DriveEasy-Rentals.git
cd DriveEasy-Rentals
```

### 2. Create & Activate a Virtual Environment

* **Windows (PowerShell):**

  ```powershell
  Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
  python -m venv .venv
  .\.venv\Scripts\Activate.ps1
  ```

* **macOS / Linux:**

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

Create a `.env` file in the project root (ignored by Git) and add your Groq API key:

```env
GROQ_API_KEY=gsk_your_api_key_here
GROQ_MODEL=openai/gpt-oss-20b
```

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

## 🛡️ Handled Error Cases

The extraction service (`src/extractor.py` & `POST /api/extract`) handles invalid inputs and model failures gracefully without crashing:

| Error Code | Trigger Condition | HTTP Status | Behavior |
| :--- | :--- | :--- | :--- |
| `NO_INPUT` | Form submitted with no file attached | `400` | Returns structured JSON error prompting for `.txt` or `.pdf` |
| `UNSUPPORTED_FORMAT` | File extension other than `.txt` or `.pdf` | `422` | Rejects file before calling the LLM |
| `EMPTY_DOCUMENT` | Blank `.txt` or `.pdf` with no extractable text | `422` | Detects empty content and stops early |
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
| `issue_date` | `string \| null` | ✅ | Normalized ISO issue date (`YYYY-MM-DD`) | `"2026-08-14"` |
| `pickup_date` | `string \| null` | ✅ | Normalized ISO pickup date (`YYYY-MM-DD`) | `"2026-08-16"` |
| `return_date` | `string \| null` | ✅ | Normalized ISO return date (`YYYY-MM-DD`) | `"2026-08-20"` |
| `party_name` | `string` | ✅ | Supplier company name or customer full name | `"Sarah Jenkins"` |
| `vehicle` | `object \| null` | ✅ | Nested `{make, model, year, license_plate}` or `null` | `{"make": "Toyota", ...}` |
| `line_items` | `array[object]` | ✅ | List of `{description, quantity, unit_price, amount}` | `[{"description": ...}]` |
| `subtotal` | `number \| null` | ✅ | Pre-tax sum of line items | `260.0` |
| `tax` | `number \| null` | ✅ | Sales or rental tax amount (`null` if omitted) | `26.0` |
| `total` | `number` | ✅ | Final payable total | `286.0` |
| `currency` | `string` (enum) | ✅ | Three-letter ISO currency code | `"USD"` |

## 📁 Project Structure

```text
DriveEasy-Rentals/
├── README.md                      # Setup guide, schema spec, error handling & usage
├── requirements.txt               # Python dependencies
├── .env                           # Environment variables (API keys)
├── .env.example                   # Template for environment variables
├── .gitignore                     # Excludes .env, .venv, and cache artifacts
├── .gitattributes                 # Marks .pdf files as binary for Git
├── app.py                         # Flask web server & POST /api/extract endpoint
├── templates/
│   └── index.html                 # Drag-and-drop web UI for document extraction
├── schemas/
│   └── extraction_schema.json     # Draft 2020-12 JSON Schema for extracted documents
├── data/
│   ├── raw_docs/                  # 50 generated sample documents (25 .txt + 25 .pdf)
│   └── ground_truth/              # 50 matching ground-truth JSON files (doc_001..doc_050)
└── src/
    ├── generate_data.py           # Deterministic synthetic invoice & rental form generator
    ├── validate_gt.py             # Schema validator for ground-truth JSON records
    └── extractor.py               # Groq LLM prompt, parser, schema validator & error handling
```