import json
import sys
from pathlib import Path
from jsonschema import Draft202012Validator

SCHEMA_PATH = Path("schemas/extraction_schema.json")
GT_DIR = Path("data/ground_truth")


def main() -> None:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)

    gt_files = sorted(GT_DIR.glob("doc_*.json"))
    if not gt_files:
        print("ERROR: No ground-truth JSON files found. Run 'python src/generate_data.py' first.")
        sys.exit(1)

    errors_found = 0
    for gt_file in gt_files:
        record = json.loads(gt_file.read_text(encoding="utf-8"))
        errors = sorted(validator.iter_errors(record), key=lambda e: e.path)
        if errors:
            errors_found += 1
            print(f"[FAIL] {gt_file.name}:")
            for err in errors:
                print(f"  - Path {list(err.path)}: {err.message}")

    if errors_found:
        print(f"\nValidation failed for {errors_found}/{len(gt_files)} files.")
        sys.exit(1)

    print(f"SUCCESS: All {len(gt_files)} ground-truth records validated cleanly against '{SCHEMA_PATH}'.")


if __name__ == "__main__":
    main()