"""Generate paired completions and evaluate one checkpoint, optionally disabling a component."""

import argparse
import json
from pathlib import Path

from firma.data import DATA, pairs, write_rows
from firma.score import F2I, I2F, fresh
from firma_model import VARIANTS, load


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument(
        "--base", help="Override the saved location of the same base weights"
    )
    parser.add_argument("--data", type=Path, default=DATA / "test.jsonl")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--variant", choices=VARIANTS, default="full")
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--max-new-tokens", type=int, default=128)
    a = parser.parse_args()
    if a.limit is not None and a.limit <= 0:
        parser.error("--limit must be positive")
    refs = pairs(a.data)[: a.limit]
    if a.out.exists():
        parser.error("Choose a new output directory")
    model, tok = load(checkpoint=a.checkpoint, device=a.device, base_override=a.base)
    predictions = []
    for ref in refs:
        result = {"id": ref["id"]}
        for d, field, label in ((0, "formal", F2I), (1, "informal", I2F)):
            result[label] = model.translate(
                tok, ref[field], d, a.max_new_tokens, a.variant
            )
        predictions.append(result)
    report = {
        "variant": a.variant,
        "settings": vars(a),
        "scores": fresh(refs, predictions),
    }
    write_rows(a.out / "predictions.jsonl", predictions)
    write_rows(a.out / "references.jsonl", refs)
    (a.out / "metrics.json").write_text(
        json.dumps(report, indent=2, default=str), encoding="utf-8"
    )
    print(report["scores"])


if __name__ == "__main__":
    main()
