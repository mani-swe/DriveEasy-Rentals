# 🚗 DriveEasy Rentals — Invoice & Form Extraction Service

An AI-powered structured document extraction service built for **DriveEasy Rentals**. Given a fresh clone, a colleague or client can set up the service, extract validated JSON from `.pdf` or `.txt` supplier invoices and customer rental agreements via the web UI or `POST /api/extract` (including one-click **Copy JSON** and **Download .json**), verify batch accuracy against ground truth, run adversarial security tests, and deploy locally or to Vercel.

> **⚠️ Sample Data Disclaimer:** All sample files in `data/raw_docs/` and ground-truth records in `data/ground_truth/` are **100% synthetic, computer-generated sample data** created using `Faker` and `ReportLab` for development, evaluation, and testing. They do not represent real customers, suppliers, vehicles, or financial transactions.

> **⚡ Deploy in 60 Seconds:** Live at <https://driveeasy-rentals.vercel.app/> • Local start: `powershell -ExecutionPolicy Bypass -File .\scripts\start_local.ps1` • Estimated cost: **`~$0.000165 / document`** (`~$1.65 / month` at `10,000` docs/month on Groq `openai/gpt-oss-20b`).

## 📥 Setup & Repeatable Deployment (Fresh Clone Guide)

### Prerequisites
* **Python 3.10+**
* **Git**
* A **Groq API Key** (`GROQ_API_KEY`)

### 1. Clone, Configure Environment & Install Dependencies
```bash
git clone https://github.com/mani-swe/DriveEasy-Rentals.git
cd DriveEasy-Rentals
Copy-Item .env.example .env
```
Edit `.env` and set your key and model:
```env
GROQ_API_KEY=gsk_your_api_key_here
GROQ_MODEL=openai/gpt-oss-20b
```
Create and activate a virtual environment, then install dependencies:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 2. Run Locally (One-Command Script)
```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\start_local.ps1
```
* Web UI: **`http://127.0.0.1:5000`**
* Health check: **`http://127.0.0.1:5000/health`**

### 3. Deploy to Vercel
1. Push changes to GitHub (`https://github.com/mani-swe/DriveEasy-Rentals.git`) and import the repository into [Vercel](https://vercel.com/new) (`vercel.json` configures `app.py` with `maxDuration: 60`).
2. Add environment variables in Vercel Project Settings: `GROQ_API_KEY` and `GROQ_MODEL=openai/gpt-oss-20b`.
3. Deploy and verify **`https://driveeasy-rentals.vercel.app/`** and **`https://driveeasy-rentals.vercel.app/health`**.

### 4. Demo Video:
* You can see demo video by visiting the following link:
```text
https://drive.google.com/file/d/16vKIU51H81L1tdMbmty3rHDNPdfNtr8f/view?usp=sharing
```

## ▶️ Usage & Verification Commands

### Web UI & REST API (`app.py`, `templates/index.html`)
* Open the web UI, select or drag-and-drop a single `.pdf` or `.txt` file (`<= 5 MB`), click **Extract Structured JSON**, inspect the validated JSON result, and use **Copy JSON** or **Download .json** to export immediately.
* API endpoints:
  * `GET /health` — Service and configured model status.
  * `POST /api/extract` — Multipart form upload with field name `document` (`.pdf` or `.txt`).

### Synthetic Dataset & Ground-Truth Validation
```powershell
python src/generate_data.py
python src/validate_gt.py
```

### Batch Accuracy Evaluation
```powershell
python -m src.evaluate
```
Generates [reports/accuracy_report.md](reports/accuracy_report.md) and `reports/eval_details.json`.

### Adversarial Test Suite
```powershell
python -m pytest -v
```
Runs all `7` adversarial test cases in `tests/test_adversarial.py`.

## 📊 Accuracy Results & Architecture Decision

Evaluated across all `50` synthetic documents (`25` `.txt` + `25` `.pdf`) using Groq `openai/gpt-oss-20b`:
* **Documents Succeeded:** `50 / 50` (`0` failed)
* **Overall Field Accuracy:** **`100.00%`** (`600 / 600` field checks matched)
* **Full-Document Exact Match:** **`100.00%`** (`50 / 50` documents matched 100% of fields)

| Field | Correct | Total | Accuracy (%) |
| :--- | :---: | :---: | :---: |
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

* **Detailed Evaluation:** [reports/accuracy_report.md](reports/accuracy_report.md)
* **Architecture Decision Record:** [docs/adr-001-extraction-approach.md](docs/adr-001-extraction-approach.md)

## 💰 Token Usage & Cost Estimation

Based on `openai/gpt-oss-20b` via Groq at reference rates of **`$0.075` / 1M input tokens** and **`$0.30` / 1M output tokens** (verify live provider pricing and rate limits before production commitments), averaging `~1,000` input tokens and `~300` output tokens per document (`~$0.000165 / document`):

| Monthly Volume | Input Tokens | Output Tokens | Estimated Monthly LLM Cost |
| :--- | ---: | ---: | ---: |
| **1,000 docs / month** | 1,000,000 | 300,000 | **~$0.17 / month** |
| **10,000 docs / month** | 10,000,000 | 3,000,000 | **~$1.65 / month** |
| **100,000 docs / month** | 100,000,000 | 30,000,000 | **~$16.50 / month** |

* **Full Report:** [docs/cost_estimation_report.md](docs/cost_estimation_report.md)

## 🔒 Security Notes

* **Input Caps & Format Controls:** Flask enforces a `5 MB` upload limit, `POST /api/extract` only accepts `.pdf` and `.txt` files, temporary files are deleted in a `finally` block, and `src/extractor.py` enforces `MAX_TEXT_CHARS = 25000` (`DOCUMENT_TOO_LARGE`).
* **Prompt Injection & Schema Defense:** System prompts separate untrusted document text from extraction rules (`temperature=0.0`), and all outputs must pass `jsonschema` Draft 2020-12 validation (`additionalProperties: false`).
* **Secrets Management:** `.env` is gitignored; `.env.example` holds placeholders only.
* **Adversarial Tests & Review:** `7/7` tests pass in `tests/test_adversarial.py`; see [docs/security_quality_review.md](docs/security_quality_review.md).

## 🚫 Limitations & What This Tool Must Not Be Used For

Being transparent about boundaries is essential before relying on this service in production:
* **Scanned / Image-Only PDFs & Handwriting:** `pypdf` extracts embedded text layers only. Scanned image PDFs, photographs of receipts, or handwritten forms without an embedded text layer will fail text extraction (`EMPTY_DOCUMENT`) because OCR is not included.
* **Financial Accounting, Tax Filing & Autonomous Payments:** Schema validation checks data types and structure (`total` being a number), not accounting arithmetic or tax compliance. Do **not** use unreviewed outputs to post general-ledger entries, file taxes, or authorize payouts without human verification.
* **High-Security / Adversarial Environments:** Prompt hardening and schema validation reduce—but cannot 100% eliminate—prompt injection or subtle semantic spoofing in untrusted documents. Do **not** expose this service as an unauthenticated public endpoint processing sensitive PII or high-value financial records without authentication, rate limiting, and audit logging.
* **Multi-File Batch Jobs or Long-Running Background Workflows:** The web UI and API process one file per request within serverless/request timeout limits (`MAX_CONTENT_LENGTH = 5 MB`, `MAX_TEXT_CHARS = 25000`).

## 📚 JSON Schema (`schemas/extraction_schema.json`)

| Field | Type | Required | Description |
| :--- | :--- | :---: | :--- |
| `doc_id` | `string` | ✅ | Document identifier without extension |
| `doc_type` | `"invoice" \| "rental_form"` | ✅ | Document category |
| `source_format` | `"pdf" \| "txt"` | ✅ | Source file extension |
| `document_number` | `string` | ✅ | Invoice number or rental agreement number |
| `issue_date` | `string \| null` | ✅ | Normalized date (`YYYY-MM-DD`) or `null` |
| `pickup_date` | `string \| null` | ✅ | Normalized pickup date (`YYYY-MM-DD`) or `null` |
| `return_date` | `string \| null` | ✅ | Normalized return date (`YYYY-MM-DD`) or `null` |
| `party_name` | `string` | ✅ | Supplier company name or customer full name |
| `vehicle` | `object \| null` | ✅ | `{make, model, year, license_plate}` or `null` |
| `line_items` | `array[object]` | ✅ | `{description, quantity, unit_price, amount}` items |
| `subtotal` | `number \| null` | ✅ | Pre-tax subtotal or `null` |
| `tax` | `number \| null` | ✅ | Tax amount or `null` |
| `total` | `number` | ✅ | Final total amount |
| `currency` | `string` | ✅ | Three-letter ISO currency code |

## 📁 Project Structure

```text
DriveEasy-Rentals/
├── README.md
├── requirements.txt
├── vercel.json
├── .env
├── .env.example
├── .gitignore
├── .gitattributes
├── app.py
├── scripts/
│   └── start_local.ps1
├── templates/
│   └── index.html
├── schemas/
│   └── extraction_schema.json
├── docs/
│   ├── adr-001-extraction-approach.md
│   ├── security_quality_review.md
│   └── cost_estimation_report.md
├── reports/
│   ├── accuracy_report.md
│   └── eval_details.json
├── data/
│   ├── raw_docs/
│   └── ground_truth/
├── src/
│   ├── __init__.py
│   ├── generate_data.py
│   ├── validate_gt.py
│   ├── extractor.py
│   └── evaluate.py
└── tests/
    └── test_adversarial.py
```