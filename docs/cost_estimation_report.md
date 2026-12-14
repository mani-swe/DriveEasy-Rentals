# Token Usage & Cost Estimation Report — DriveEasy Extraction Service

- **Model:** `openai/gpt-oss-20b` via Groq API
- **Extraction Pattern:** Single-pass structured JSON extraction (`temperature=0.0`, `MAX_TEXT_CHARS=25000`)

## 1. Per-Document Token Assumptions

Typical invoices and rental forms in the 50-document dataset are short-to-medium text/PDF documents:

- **System + Schema Prompt:** ~650 tokens
- **Document Text (extracted via `pypdf` or `.txt`):** ~350 tokens average
- **Total Input Tokens / Document:** ~1,000 tokens
- **JSON Output Tokens / Document:** ~300 tokens

## 2. Estimated Cost Breakdown (`openai/gpt-oss-20b` on Groq)

Using reference Groq `openai/gpt-oss-20b` pricing of **$0.075 per 1M input tokens** and **$0.30 per 1M output tokens** (note: provider rates and tiers can vary over time; verify current console rates before billing commitments):

- **Cost per 1 document:**
  - Input: `(1,000 / 1,000,000) * $0.075 = $0.000075`
  - Output: `(300 / 1,000,000) * $0.30 = $0.000090`
  - **Total per document:** **~$0.000165** (~0.0165 cents)

| Monthly Volume           | Input Tokens | Output Tokens | Estimated Monthly LLM Cost |
| :----------------------- | :----------- | :------------ | :------------------------- |
| **1,000 docs / month**   | 1,000,000    | 300,000       | **~$0.17 / month**         |
| **10,000 docs / month**  | 10,000,000   | 3,000,000     | **~$1.65 / month**         |
| **100,000 docs / month** | 100,000,000  | 30,000,000    | **~$16.50 / month**        |

_(Groq also offers a free developer tier with rate/daily token caps for testing, and paid/batch/caching options depending on workload.)_

## 3. Hosting & Cost Optimization Notes

- **Vercel Free Limit Check:** Check uncompressed project/dependency bundle size before deploying. Vercel free tier has bundle/function limits—if deployment fails due to limits, run locally via `scripts/start_local.ps1` and record a 2–3 minute demo walkthrough as approved.
- **Cost Controls Already Built In:**
  - Single-pass call per document (no multi-turn retry loops on normal runs).
  - `MAX_TEXT_CHARS = 25000` cap prevents accidental huge-document token spikes.
  - `5 MB` upload limit in Flask blocks oversized payloads early.
