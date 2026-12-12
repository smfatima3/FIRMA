"""Single-device LoRA training in both directions, selecting the best validation epoch."""

import argparse
import json
from functools import partial
from pathlib import Path

import torch
from torch.utils.data import DataLoader

from firma.data import DATA, check_splits, pairs, sha
from firma_model import FIRMAConfig, FIRMADataset, collate, load


def epoch(model, loader, optimizer=None):
    model.train(optimizer is not None)
    total = count = 0
    for batch in loader:
        batch = {k: v.to(model.device) for k, v in batch.items()}
        with torch.set_grad_enabled(optimizer is not None):
            loss = model(**batch)
            if optimizer is not None:
                optimizer.zero_grad(set_to_none=True)
                loss.backward()
                torch.nn.utils.clip_grad_norm_(
                    model.parameters(), 1.0, error_if_nonfinite=True
                )
                optimizer.step()
        n = len(batch["input_ids"])
        count += n
        total += loss.item() * n
    return total / count


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base", required=True, help="Qwen model ID or local directory")
    p.add_argument("--data", type=Path, default=DATA)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument(
        "--limit", type=int, help="First N pairs in each split for smoke tests"
    )
    p.add_argument("--epochs", type=int, default=1)
    p.add_argument("--batch-size", type=int, default=2)
    p.add_argument("--max-length", type=int, default=512)
    p.add_argument("--lr", type=float, default=2e-4)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--device", default="cpu")
    p.add_argument("--four-bit", action="store_true")
    a = p.parse_args()
    if min(a.epochs, a.batch_size, a.max_length, a.lr) <= 0 or (
        a.limit is not None and a.limit < 1
    ):
        p.error("Training counts and learning rate must be positive")
    if a.out.exists():
        p.error("Choose a new output directory to avoid overwriting a run")
    torch.manual_seed(a.seed)
    files = {s: a.data / f"{s}.jsonl" for s in ("train", "valid", "test")}
    records = {s: pairs(path) for s, path in files.items()}
    check_splits(records)
    config = FIRMAConfig(a.base, max_length=a.max_length, four_bit=a.four_bit)
    model, tok = load(config, device=a.device)
    if a.max_length > model.base.config.max_position_embeddings:
        p.error("Maximum length exceeds the model context")
    metadata = {
        "arguments": vars(a),
        "sha256": {s: sha(f) for s, f in files.items()},
        "history": [],
    }
    loaders = {}
    for split in ("train", "valid"):
        dataset = FIRMADataset(records[split][: a.limit], tok, a.max_length)
        loaders[split] = DataLoader(
            dataset,
            batch_size=a.batch_size,
            shuffle=split == "train",
            collate_fn=partial(collate, pad_id=tok.pad_token_id),
        )
        metadata[split] = {
            "used_pairs": len(dataset) // 2,
            "excluded_ids": dataset.excluded,
        }
        print(
            f"{split}: {len(dataset) // 2} pairs, {len(dataset.excluded)} over budget"
        )
    optimizer = torch.optim.AdamW(
        (v for v in model.parameters() if v.requires_grad), lr=a.lr
    )
    best = float("inf")
    for number in range(1, a.epochs + 1):
        train = epoch(model, loaders["train"], optimizer)
        with torch.inference_mode():
            valid = epoch(model, loaders["valid"])
        stats = {"epoch": number, "train_loss": train, "valid_loss": valid}
        print(stats)
        metadata["history"].append(stats)
        if valid < best:
            best = valid
            metadata["best_epoch"] = number
            model.save(tok, a.out)
        (a.out / "run.json").write_text(
            json.dumps(metadata, indent=2, default=str, allow_nan=False),
            encoding="utf-8",
        )


if __name__ == "__main__":
    main()
