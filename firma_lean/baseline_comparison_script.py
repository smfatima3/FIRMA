"""Recompute coverage and paired text scores for two matched evaluation runs."""

import argparse
import json
from pathlib import Path

from firma.data import pairs, rows

from .evaluate_firma_lean import DIRECTIONS, index, report


def read_run(path):
    meta = json.loads((path / "report.json").read_text(encoding="utf-8"))
    return meta, pairs(path / "references.jsonl"), list(rows(path / "predictions.jsonl"))


def compare(left, right):
    lm, refs, lp = left
    rm, other, rp = right
    if lm["protocol"] != rm["protocol"]:
        raise ValueError("Mismatched splits, prompts, directions or decoding budgets")
    if sorted(refs, key=lambda r: r["id"]) != sorted(other, key=lambda r: r["id"]):
        raise ValueError("Mismatched references")
    a, b = index(refs, lp), index(refs, rp)
    common = {
        (key, d) for key in a for d, _, _ in DIRECTIONS
        if a[key][d] is not None and b[key][d] is not None
    }
    return {
        "protocol": lm["protocol"],
        "runs": [
            {"system": meta["system"], "all": report(refs, pred),
             "shared_successes": report(refs, pred, common)}
            for meta, pred in ((lm, lp), (rm, rp))
        ],
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("left", type=Path)
    p.add_argument("right", type=Path)
    args = p.parse_args(argv)
    result = compare(read_run(args.left), read_run(args.right))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
