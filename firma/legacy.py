"""Recover an optional, separate dataset from the earlier local experiments.

No original row text is needed for a public rebuild. With --original, audit
the legacy JSON arrays against pinned upstream snapshots and emit an ID map.
"""

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from .build import fetch
from .data import DATA, check_splits, key, keys, rows, write_rows

PROOFNET = "UDACA/proofnet-v2-lean4"
MINI = "cat-searcher/minif2f-lean4"
PROOFNET_REV = "46b2264c163cb178f441ebafb1c32d5d04bc27ce"
MINI_REV = "70a1249ce240667f6bcdd1ccd62f847f0e065d57"
HASHES = {
    "validation-00000-of-00001.parquet": "14ce4c28d2be522adc3b930e9df55a2ad6963d20598a7ac00a32de12cd0e20c0",
    "test-00000-of-00001.parquet": "540cdd5d3a4eac3b1b9767f5fb7c31545d58e15891390faaa6ee10a86327a7dc",
    "valid.jsonl": "d5ef57dd521e0e6f4a39fd8501fb1af3a23ffd72ac578cb8da444046611376ab",
    "test.jsonl": "5eedbd2c3268cd84072f9fa496aa166c69987bf54b0f982d979f3c2ac4331dd4",
}


def decode_legacy(s):
    # One extra escaping layer on the old training rows only. Never use unicode_escape on UTF-8.
    return re.sub(
        r'\\(?:u[\da-fA-F]{4}(?:\\u[\da-fA-F]{4})?|[ntr"\\])',
        lambda m: json.loads('"' + m[0] + '"'),
        s,
    )


def match(original, upstream):
    by_text = defaultdict(list)
    names = set()
    for k, r in upstream.items():
        names.add(r["name"])
        by_text[key(r["nl_statement"])].append(k)
    seen = set()
    for number, item in enumerate(original, 1):
        formal = decode_legacy(item["formal_statement"])
        text = key(decode_legacy(item["informal_statement"]))
        header = re.match(r"\s*theorem\s+(\S+)", formal)
        name = header[1] if header else None
        candidates = [k for k in by_text[text] if upstream[k]["name"] == name]
        if len(candidates) == 1:
            source = candidates[0]
            status = "repeated" if source in seen else "selected"
            seen.add(source)
        else:
            source = None
            status = (
                "conflict"
                if name in names and by_text[text] and not candidates
                else "unresolved"
            )
        yield dict(row=number, status=status, source=source)


def recover(cache, out, original=None):
    from pyarrow.parquet import read_table

    upstream = {}
    for split in ("validation", "test"):
        file = f"{split}-00000-of-00001.parquet"
        path = fetch(cache / file, PROOFNET, PROOFNET_REV, "data/" + file, HASHES[file])
        for pos, row in enumerate(read_table(path).to_pylist()):
            upstream[f"{split}/{pos}"] = row
    if original:
        mapping = list(
            match(
                json.loads((original / "train_clean.json").read_text(encoding="utf-8")),
                upstream,
            )
        )
        write_rows(out / "legacy-map.jsonl", mapping)
    else:
        mapping = list(rows(DATA / "legacy-map.jsonl"))
    result = {"train": []}
    for link in mapping:
        if link["status"] == "selected":
            source = link["source"]
            r = upstream[source]
            result["train"].append(
                dict(
                    id="proofnet/" + source,
                    formal=r["formal_statement"],
                    informal=r["nl_statement"],
                    name=r["name"],
                )
            )
    for split in ("valid", "test"):
        file = split + ".jsonl"
        raw = list(rows(fetch(cache / file, MINI, MINI_REV, file, HASHES[file])))
        if original:
            old = json.loads(
                (original / f"{split}_clean.json").read_text(encoding="utf-8")
            )
            if len(raw) != len(old) or any(
                x[k] != y[k]
                for x, y in zip(raw, old)
                for k in ("formal_statement", "informal_stmt")
            ):
                raise ValueError(f"Local {split} differs from miniF2F")
        result[split] = [
            dict(id=r["id"], formal=r["formal_statement"], informal=r["informal_stmt"])
            for r in raw
        ]
    # Preserve test problems. Record exclusions from the lower-priority splits.
    seen = [set(), set(), set()]
    excluded = []
    for split in ("test", "valid", "train"):
        keep = []
        for r in result[split]:
            if any(k in index for k, index in zip(keys(r), seen)):
                excluded.append({"split": split, "id": r["id"]})
                continue
            keep.append(r)
            for k, index in zip(keys(r), seen):
                index.add(k)
        result[split] = keep
    write_rows(out / "duplicates.jsonl", excluded)
    check_splits(result)
    for name, records in result.items():
        write_rows(out / f"{name}.jsonl", records)
    print(dict(Counter(r["status"] for r in mapping)))
    print({k: len(v) for k, v in result.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path("cache"))
    parser.add_argument("--original", type=Path)
    parser.add_argument("--out", type=Path, default=Path("runs/legacy"))
    args = parser.parse_args()
    if args.out.resolve() == DATA.resolve() or args.out.exists():
        parser.error("Choose a new directory, separate from the main release")
    recover(args.cache, args.out, args.original)
