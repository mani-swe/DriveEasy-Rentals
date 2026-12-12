import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd

from src.extractor import DEFAULT_MODEL, ExtractionError, extract_document

RAW_DOCS_DIR = Path("data/raw_docs")
GT_DIR = Path("data/ground_truth")
REPORTS_DIR = Path("reports")

# Fields evaluated from the extraction schema (excluding internal doc_id/source_format)
EVAL_FIELDS = [
    "doc_type",
    "document_number",
    "issue_date",
    "pickup_date",
    "return_date",
    "party_name",
    "vehicle",
    "line_items",
    "subtotal",
    "tax",
    "total",
    "currency",
]


def _normalize_str(val: Any) -> str:
    return " ".join(str(val).strip().lower().split())


def _normalize_line_items(items: Any) -> List[Tuple[str, float, float, float]]:
    if not isinstance(items, list):
        return []
    normalized = []
    for item in items:
        if not isinstance(item, dict):
            continue
        try:
            desc = _normalize_str(item.get("description", ""))
            qty = round(float(item.get("quantity", 0.0)), 2)
            unit = round(float(item.get("unit_price", 0.0)), 2)
            amt = round(float(item.get("amount", 0.0)), 2)
            normalized.append((desc, qty, unit, amt))
        except (TypeError, ValueError):
            continue
    return sorted(normalized)


def _normalize_vehicle(veh: Any) -> Optional[Tuple[str, str, int, str]]:
    if veh is None:
        return None
    if not isinstance(veh, dict):
        return None
    try:
        make = _normalize_str(veh.get("make", ""))
        model = _normalize_str(veh.get("model", ""))
        year = int(veh.get("year", -1))
        plate = _normalize_str(veh.get("license_plate", ""))
        return (make, model, year, plate)
    except (TypeError, ValueError):
        return None


def field_matches(field: str, predicted: Any, expected: Any) -> bool:
    """Compare a single predicted field against ground truth."""
    if expected is None:
        return predicted is None
    if predicted is None:
        return False

    if field in {"subtotal", "tax", "total"}:
        try:
            return abs(float(predicted) - float(expected)) <= 0.02
        except (TypeError, ValueError):
            return False

    if field == "vehicle":
        return _normalize_vehicle(predicted) == _normalize_vehicle(expected)

    if field == "line_items":
        return _normalize_line_items(predicted) == _normalize_line_items(expected)

    if isinstance(expected, str):
        return _normalize_str(predicted) == _normalize_str(expected)

    return predicted == expected


def run_evaluation(
    model: str = DEFAULT_MODEL,
    delay_seconds: float = 0.4,
    limit: Optional[int] = None,
) -> Dict[str, Any]:
    gt_files = sorted(GT_DIR.glob("doc_*.json"))
    if limit is not None:
        gt_files = gt_files[:limit]

    if not gt_files:
        raise FileNotFoundError(f"No ground-truth files found in '{GT_DIR}'.")

    per_field_hits: Dict[str, int] = {f: 0 for f in EVAL_FIELDS}
    per_field_totals: Dict[str, int] = {f: 0 for f in EVAL_FIELDS}
    doc_records: List[Dict[str, Any]] = []

    succeeded_docs = 0
    failed_docs = 0
    full_doc_exact_matches = 0

    for gt_path in gt_files:
        doc_id = gt_path.stem
        gt_data = json.loads(gt_path.read_text(encoding="utf-8"))
        source_format = gt_data.get("source_format", "txt")
        doc_path = RAW_DOCS_DIR / f"{doc_id}.{source_format}"

        try:
            pred_data = extract_document(doc_path, model=model)
            succeeded_docs += 1

            field_results: Dict[str, bool] = {}
            for field in EVAL_FIELDS:
                matched = field_matches(field, pred_data.get(field), gt_data.get(field))
                field_results[field] = matched
                per_field_totals[field] += 1
                if matched:
                    per_field_hits[field] += 1

            all_match = all(field_results.values())
            if all_match:
                full_doc_exact_matches += 1

            doc_records.append({
                "doc_id": doc_id,
                "doc_type": gt_data.get("doc_type"),
                "source_format": source_format,
                "status": "ok",
                "all_fields_exact": all_match,
                "field_matches": field_results,
                "error": None,
            })
        except ExtractionError as exc:
            failed_docs += 1
            for field in EVAL_FIELDS:
                per_field_totals[field] += 1
            doc_records.append({
                "doc_id": doc_id,
                "doc_type": gt_data.get("doc_type"),
                "source_format": source_format,
                "status": "error",
                "all_fields_exact": False,
                "field_matches": {f: False for f in EVAL_FIELDS},
                "error": exc.to_dict(),
            })

        if delay_seconds > 0:
            time.sleep(delay_seconds)

    rows = []
    total_hits = 0
    total_checks = 0
    for field in EVAL_FIELDS:
        hits = per_field_hits[field]
        count = per_field_totals[field]
        acc = (hits / count * 100.0) if count else 0.0
        total_hits += hits
        total_checks += count
        rows.append({
            "field": field,
            "correct": hits,
            "total": count,
            "accuracy_pct": round(acc, 2),
        })

    df = pd.DataFrame(rows)
    overall_field_accuracy = round((total_hits / total_checks * 100.0) if total_checks else 0.0, 2)
    full_doc_accuracy = round((full_doc_exact_matches / len(gt_files) * 100.0) if gt_files else 0.0, 2)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    details_path = REPORTS_DIR / "eval_details.json"
    report_path = REPORTS_DIR / "accuracy_report.md"

    summary = {
        "model": model,
        "total_documents": len(gt_files),
        "succeeded_documents": succeeded_docs,
        "failed_documents": failed_docs,
        "overall_field_accuracy_pct": overall_field_accuracy,
        "full_document_exact_match_pct": full_doc_accuracy,
        "full_doc_exact_matches": full_doc_exact_matches,
        "per_field": rows,
    }
    details_path.write_text(json.dumps({"summary": summary, "documents": doc_records}, indent=2), encoding="utf-8")

    md_lines = [
        "# DriveEasy Rentals — Extraction Accuracy Report",
        "",
        f"- **Model:** `{model}`",
        f"- **Evaluated Documents:** `{len(gt_files)}` (`{succeeded_docs}` succeeded, `{failed_docs}` failed)",
        f"- **Overall Field Accuracy:** **{overall_field_accuracy:.2f}%** (`{total_hits}/{total_checks}` field checks matched)",
        f"- **Full-Document Exact Match:** **{full_doc_accuracy:.2f}%** (`{full_doc_exact_matches}/{len(gt_files)}` documents had 100% of fields matching)",
        "",
        "## Per-Field Accuracy",
        "",
        "| Field | Correct | Total | Accuracy (%) |",
        "| :--- | ---: | ---: | ---: |",
    ]
    for r in rows:
        md_lines.append(f"| `{r['field']}` | {r['correct']} | {r['total']} | {r['accuracy_pct']:.2f}% |")

    md_lines.extend([
        "",
        "## Notes on Scoring & Limitations",
        "",
        "- String comparisons normalize casing and extra whitespace; date fields expect normalized `YYYY-MM-DD` values.",
        "- Numeric amounts (`subtotal`, `tax`, `total`) allow a `0.02` floating-point tolerance.",
        "- Any document where extraction raised an `ExtractionError` counts as `False` across fields so error resilience is reflected honestly.",
    ])

    report_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    summary = run_evaluation()
    print(f"Model: {summary['model']}")
    print(f"Documents: {summary['succeeded_documents']}/{summary['total_documents']} succeeded")
    print(f"Overall Field Accuracy: {summary['overall_field_accuracy_pct']:.2f}%")
    print(f"Full-Doc Exact Match: {summary['full_document_exact_match_pct']:.2f}%")
    print("Saved reports to 'reports/accuracy_report.md' and 'reports/eval_details.json'.")


if __name__ == "__main__":
    main()