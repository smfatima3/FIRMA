"""Audit the recovered Phase 1 inputs and baseline summaries without notebook setup."""

import argparse
import json
from collections import Counter

from firma.data import DATA, ROOT, rows, sha


def audit():
    archive = ROOT / "legacy"
    inputs = archive / "submission" / "math_alignment_dataset"
    reports = archive / "recovered/phase1_results/baseline_output_complete/evaluation_results"
    manifest = json.loads((archive / "manifest.json").read_text(encoding="utf-8"))
    hashes = {r["path"]: r["sha256"] for r in manifest["paths"]}

    def checked(path):
        if sha(path) != hashes[path.relative_to(archive).as_posix()]:
            raise ValueError(f"Archive mismatch for {path.name}")
        return json.loads(path.read_text(encoding="utf-8"))

    counts = {}
    for split in ("train", "valid", "test"):
        records = checked(inputs / f"{split}_clean.json")
        key = "informal_statement" if split == "train" else "informal_stmt"
        if not records or any(key not in r or "formal_statement" not in r for r in records):
            raise ValueError(f"Incomplete {split} records")
        counts[split] = len(records)
    mapping = list(rows(DATA / "legacy-map.jsonl"))
    if [r["row"] for r in mapping] != list(range(1, counts["train"] + 1)):
        raise ValueError("Training row map is incomplete or out of order")
    results = checked(reports / "all_results.json")
    if len(results) != 3 or any(
        checked(reports / f"{name}_results.json") != metrics
        for name, metrics in results.items()
    ):
        raise ValueError("Inconsistent archived baseline reports")
    return {
        "archive_rows": counts,
        "training_matches": dict(Counter(r["status"] for r in mapping)),
        "archived_baselines": results,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", action="store_true", help="List model names only")
    args = parser.parse_args(argv)
    result = audit()
    if args.summary:
        result["archived_baselines"] = sorted(result["archived_baselines"])
    print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
