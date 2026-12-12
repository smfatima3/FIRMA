"""Rescore the archive or score fresh, completion-only predictions by problem ID."""

import argparse
import json
import math
from pathlib import Path
from statistics import fmean

from rouge_score.rouge_scorer import RougeScorer
from sacrebleu.metrics import BLEU

from .data import DATA, key, pairs, rows

METRICS = ("f2i_bleu", "f2i_rouge_l", "i2f_bleu", "i2f_rouge_l")
F2I, I2F = "formal_to_informal", "informal_to_formal"
MARKERS = {F2I: "Translate to natural language:", I2F: "Translate to Lean theorem:"}
BLEU4 = BLEU(tokenize="13a", effective_order=False)
ROUGE = RougeScorer(["rougeL"], use_stemmer=True)


def metrics(reference, hypothesis):
    if not isinstance(hypothesis, str):
        raise ValueError("Prediction must be a string")
    if not hypothesis.strip():
        return 0.0, 0.0
    return (
        BLEU4.corpus_score([hypothesis], [[reference]]).score / 100,
        ROUGE.score(reference, hypothesis)["rougeL"].fmeasure,
    )


def score_pair(ref, pred):
    return (*metrics(ref["informal"], pred[F2I]), *metrics(ref["formal"], pred[I2F]))


def summary(scores):
    if not scores:
        raise ValueError("No scores")
    means = [fmean(values) for values in zip(*scores, strict=True)]
    if len(means) != 4 or not all(
        math.isfinite(v) and 0 <= v <= 1.0000001 for v in means
    ):
        raise ValueError("Expected four finite metrics in [0,1]")
    return dict(n=len(scores), **dict(zip(METRICS, means)), overall=fmean(means))


def fresh(refs, predictions):
    by_id = {}
    for p in predictions:
        if p["id"] in by_id:
            raise ValueError(f"Duplicate prediction {p['id']}")
        by_id[p["id"]] = p
    if {r["id"] for r in refs} != set(by_id):
        raise ValueError("Prediction IDs must match all reference IDs exactly")
    return {
        **summary([score_pair(r, by_id[r["id"]]) for r in refs]),
        "empty": {d: sum(not p[d].strip() for p in predictions) for d in MARKERS},
    }


def extract(text, source, direction):
    """Recover a continuation only when the source and delimiter both match."""
    prefix, marker, tail = text.partition(MARKERS[direction])
    if not marker or key(prefix) != key(source):
        raise ValueError("Could not isolate the generated continuation")
    return tail.strip()


def cleaned(record, ref, model):
    pred = record["models"][model]
    if model != "FIRMA":
        return {d: pred[d].strip() for d in MARKERS}
    result = {}
    for direction, source in [(F2I, "formal"), (I2F, "informal")]:
        if (
            ref["id"] == "lean_workbook_plus_80237"
            and direction == I2F
            and MARKERS[I2F] not in pred[direction]
        ):
            # Truncated before the separator. No identifiable continuation.
            result[direction] = ""
        else:
            result[direction] = extract(pred[direction], ref[source], direction)
    return result


def archive():
    refs = {p["id"]: p for p in pairs(DATA / "test.jsonl")}
    records = list(rows(DATA / "comparison.jsonl"))
    if list(dict.fromkeys(r["id"] for r in records)) != list(refs):
        raise ValueError("Archive/test ordering mismatch")
    result = {}
    for model in records[0]["models"]:
        historical, raw, corrected, unique = [], [], [], {}
        blanks = {d: 0 for d in MARKERS}
        for r in records:
            ref = refs[r["id"]]
            original = r["models"][model]
            historical.append(tuple(original[k] for k in METRICS))
            raw.append(score_pair(ref, original))
            pred = cleaned(r, ref, model)
            for d in MARKERS:
                blanks[d] += int(not pred[d])
            score = score_pair(ref, pred)
            corrected.append(score)
            unique.setdefault(r["id"], score)
        result[model] = {
            "stored": summary(historical),
            "raw_rescore": summary(raw),
            "completion_only": summary(corrected),
            "first_per_id": summary(list(unique.values())),
            "empty_completions": blanks,
        }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--predictions", type=Path)
    parser.add_argument("--references", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.references and not args.predictions:
        parser.error("--references requires --predictions")
    report = (
        fresh(
            pairs(args.references or DATA / "test.jsonl"), list(rows(args.predictions))
        )
        if args.predictions
        else archive()
    )
    text = json.dumps(report, indent=2, allow_nan=False)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)
