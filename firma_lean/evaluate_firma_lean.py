"""Evaluate one FIRMA checkpoint or a causal baseline on the same held-out IDs."""

import argparse
import json
from pathlib import Path

import torch

from firma.batches import encode, prompt
from firma.data import write_rows
from firma.diagnostics import flags
from firma.history import F2I, I2F
from firma.score import metrics

from .checkpoint import load_base, reload_model
from .firma_model_lean import VARIANTS, FIRMA, continuation
from .train_firma_lean import released

DIRECTIONS = ((F2I, "formal", "informal"), (I2F, "informal", "formal"))


@torch.inference_mode()
def translate(model, tok, text, direction, budget, variant="full"):
    model.eval()
    tokens = encode(tok, prompt(text, direction))
    if not tokens or not text.strip():
        raise ValueError("Empty source or prompt")
    args = (budget, tok.eos_token_id, tok.pad_token_id)
    if isinstance(model, FIRMA):
        ids = torch.tensor([tokens], device=model.device)
        directions = torch.tensor([direction], device=model.device)
        answer = model.generate(ids, directions, *args, variant=variant)
    else:
        if variant != "full":
            raise ValueError("FIRMA variants require a checkpoint")
        ids = torch.tensor([tokens], device=model.get_input_embeddings().weight.device)
        answer = continuation(model, ids, *args)
    text = tok.decode(answer, skip_special_tokens=True).strip()
    if not text:
        raise ValueError("Empty decoded answer")
    return text


def evaluate(refs, predict):
    seen = set()
    for ref in refs:
        if ref["id"] in seen:
            raise ValueError("Duplicate evaluation ID")
        seen.add(ref["id"])
        row = {"id": ref["id"], "errors": {}, "proof_status": "unchecked"}
        for i, (d, source, target) in enumerate(DIRECTIONS):
            try:
                answer = predict(ref[source], i)
                if not isinstance(answer, str) or not answer.strip():
                    raise ValueError("Empty decoded answer")
            except (ValueError, RuntimeError, OverflowError) as exc:
                row["errors"][d] = f"{type(exc).__name__}: {exc}"
                row[d] = None
                continue
            row[d] = answer
            if d == I2F:
                # The benchmark requests statements. A proof body is optional.
                row["review"] = [
                    f for f in flags(ref[target], answer) if f != "missing_body"
                ]
        yield row


def index(refs, predictions):
    expected = {r["id"] for r in refs}
    by_id = {p["id"]: p for p in predictions}
    if not refs or len(expected) != len(refs) or len(by_id) != len(predictions):
        raise ValueError("Empty evaluation or repeated ID")
    if by_id.keys() != expected:
        raise ValueError("Prediction IDs must exactly match the references")
    for p in predictions:
        for d, _, _ in DIRECTIONS:
            if d in p["errors"]:
                if p[d] is not None or not p["errors"][d]:
                    raise ValueError("Failure requires a null prediction and a reason")
            elif not isinstance(p[d], str) or not p[d].strip():
                raise ValueError("Undeclared missing prediction")
    return by_id


def report(refs, predictions, include=None):
    """Score every requested direction, giving declared failures zero credit."""
    rows = index(refs, predictions)
    out = {}
    for d, _, target in DIRECTIONS:
        total = failed = 0
        bleu = rouge = 0.0
        for ref in refs:
            key = ref["id"]
            if include is not None and (key, d) not in include:
                continue
            total += 1
            answer = rows[key][d]
            if answer is None:
                failed += 1
                continue
            b, r = metrics(ref[target], answer)
            bleu += b
            rouge += r
        out[d] = dict(
            requested=total, failed=failed, answered=total - failed,
            bleu=bleu / total if total else None,
            rouge_l=rouge / total if total else None,
        )
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--checkpoint", type=Path)
    mode.add_argument("--base", help="Unmodified baseline model ID or directory")
    p.add_argument("--revision", help="Baseline revision")
    p.add_argument("--variant", choices=VARIANTS, default="full")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--device", default="cpu")
    p.add_argument("--limit", type=int)
    p.add_argument("--max-new-tokens", type=int, default=128)
    args = p.parse_args(argv)
    if args.out.exists() or args.max_new_tokens < 1:
        p.error("Use a fresh directory and a positive generation budget")
    if args.base and args.variant != "full":
        p.error("Only FIRMA checkpoints support variants")
    if args.checkpoint and args.revision:
        p.error("Checkpoint evaluation uses its saved revision")
    splits, hashes = released(args.limit)
    refs = splits["test"]
    if args.checkpoint:
        model, tok, meta = reload_model(args.checkpoint, hashes, args.device)
        system = {k: meta[k] for k in ("base", "revision", "weights_sha256")}
        system["variant"] = args.variant
    else:
        model, tok, revision = load_base(args.base, args.revision, args.device)
        system = {"base": args.base, "revision": revision, "baseline": True}

    def predict(text, direction):
        return translate(model, tok, text, direction, args.max_new_tokens, args.variant)

    predictions = list(evaluate(refs, predict))
    scores = report(refs, predictions)
    protocol = dict(
        splits=hashes, directions=[F2I, I2F], max_new_tokens=args.max_new_tokens,
        decoding="greedy", prompt="statement-v1",
    )
    output = {"system": system, "protocol": protocol, "scores": scores}
    text = json.dumps(output, indent=2, allow_nan=False)
    args.out.mkdir(parents=True, exist_ok=False)
    write_rows(args.out / "references.jsonl", refs)
    write_rows(args.out / "predictions.jsonl", predictions)
    (args.out / "report.json").write_text(text + "\n", encoding="utf-8")
    print(text)
    if any(item["failed"] for item in scores.values()):
        raise SystemExit("Incomplete evaluation. See predictions.jsonl for errors.")


if __name__ == "__main__":
    main()
