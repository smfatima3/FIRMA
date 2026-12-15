"""Train the corrected Lean model on the fixed FIRMA statement splits."""

import argparse
import json
import math
from functools import partial
from pathlib import Path

import torch
from torch.utils.data import DataLoader

from firma.batches import FIRMADataset, collate
from firma.data import DATA, SPLITS, check_splits, pairs, sha, validate

from .checkpoint import FORMAT, fingerprint, load_base, wrap, write_checkpoint


def select(splits, limit=None):
    if limit is not None and limit < 1:
        raise ValueError("A sample limit must be positive")
    if set(splits) != set(SPLITS) or not all(splits.values()):
        raise ValueError("Expected three nonempty published splits")
    check_splits(splits)
    return {s: splits[s][:limit] for s in SPLITS}


def released(limit=None):
    # Validate the complete release before taking even a one-example sample.
    validate(DATA)
    paths = {s: DATA / f"{s}.jsonl" for s in SPLITS}
    selected = select({s: pairs(p) for s, p in paths.items()}, limit)
    return selected, {s: sha(p) for s, p in paths.items()}


def epoch(model, batches, optimizer=None):
    """Update on the combined loss. Report translation NLL per target token."""
    model.train(optimizer is not None)
    total = count = 0
    for batch in batches:
        batch = {k: v.to(model.device) for k, v in batch.items()}
        with torch.set_grad_enabled(optimizer is not None):
            result = model(**batch)
            if optimizer is not None:
                optimizer.zero_grad(set_to_none=True)
                result["loss"].backward()
                torch.nn.utils.clip_grad_norm_(
                    model.parameters(), 1.0, error_if_nonfinite=True
                )
                optimizer.step()
        size = int(batch["labels"].ne(-100).sum())
        total += result["translation_loss"].item() * size
        count += size
    if not count:
        raise ValueError("No target tokens")
    return total / count


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base", required=True, help="Qwen causal LM, Hub ID or directory")
    p.add_argument("--revision", help="Commit hash for the base model and tokenizer")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--device", default="cpu")
    p.add_argument("--limit", type=int, help="First N pairs per split")
    p.add_argument("--max-length", type=int, default=512)
    p.add_argument("--batch-size", type=int, default=1)
    p.add_argument("--epochs", type=int, default=1)
    p.add_argument("--rank", type=int, default=32)
    p.add_argument("--lr", type=float, default=3e-5)
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args(argv)
    if (min(args.max_length, args.epochs, args.batch_size, args.rank, args.lr) <= 0
            or not math.isfinite(args.lr)):
        p.error("Use positive counts and a finite positive learning rate")
    if args.out.exists():
        p.error("Choose a fresh output directory")
    torch.manual_seed(args.seed)
    splits, hashes = released(args.limit)
    base, tok, revision = load_base(args.base, args.revision, args.device)
    if args.max_length > base.config.max_position_embeddings:
        p.error("Training length exceeds the base context")
    model = wrap(base, args.rank)
    meta = dict(
        format=FORMAT, base=args.base, revision=revision, rank=args.rank,
        splits=hashes, tokenizer_sha256=fingerprint(tok),
        arguments={**vars(args), "out": str(args.out)}, history=[],
    )
    loaders = {}
    for split in ("train", "valid"):
        ds = FIRMADataset(splits[split], tok, args.max_length)
        meta[split] = {"used_pairs": len(ds) // 2, "excluded_ids": ds.excluded}
        print(split, meta[split])
        loaders[split] = DataLoader(
            ds, batch_size=args.batch_size, shuffle=split == "train",
            collate_fn=partial(collate, pad_id=tok.pad_token_id),
        )
    optimizer = torch.optim.AdamW(
        [p for p in model.parameters() if p.requires_grad], lr=args.lr
    )
    args.out.mkdir(parents=True, exist_ok=False)
    best = math.inf
    for i in range(1, args.epochs + 1):
        train = epoch(model, loaders["train"], optimizer)
        valid = epoch(model, loaders["valid"])
        stats = {"epoch": i, "train_nll": train, "valid_nll": valid}
        print(stats)
        meta["history"].append(stats)
        if valid < best:
            best = valid
            meta["best_epoch"] = i
            write_checkpoint(args.out, model, meta)
        (args.out / "history.json").write_text(
            json.dumps(meta["history"], indent=2, allow_nan=False) + "\n",
            encoding="utf-8",
        )


if __name__ == "__main__":
    main()
