"""Rebuild the release splits from a pinned Lean-Workbook file and ordered run IDs."""

import argparse
import hashlib
import json
import re
import shutil
import urllib.request
from collections import Counter
from pathlib import Path

from .data import (
    DATA,
    HISTORY,
    SPLITS,
    check_splits,
    keys,
    rows,
    sha,
    statement,
    structure_issue,
    write_rows,
)

SOURCE = "internlm/Lean-Workbook"
REVISION = "2e066e310b2c6d2c27616927ae131f82901c8f1c"
DIGEST = "80275c48d2ec0f989aadb248380f37b9da5131c48a17a7a92898f760c2c663f2"
ARCHIVES = ("history/comparison.jsonl.gz", "ablation.jsonl", "additional.jsonl")
EXTRAS = ("history/test.jsonl.gz", "legacy-map.jsonl", "review.jsonl",
          "verification.jsonl", "proved.jsonl")


def write_manifest(folder, dropped):
    meta = {}
    for name in (*(f"{s}.jsonl" for s in SPLITS), *ARCHIVES, *EXTRAS):
        file = folder / name
        meta[name] = {"rows": sum(1 for _ in rows(file)), "sha256": sha(file)}
    manifest = {
        "source": SOURCE,
        "revision": REVISION,
        "sha256": DIGEST,
        "excluded": dict(dropped),
        "files": meta,
    }
    (folder / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    return manifest


def fetch(path, source, revision, name, digest):
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        url = f"https://huggingface.co/datasets/{source}/resolve/{revision}/{name}"
        with urllib.request.urlopen(url, timeout=90) as response:
            payload = response.read()
        if hashlib.sha256(payload).hexdigest() != digest:
            raise ValueError(f"Download checksum failed for {name}")
        path.write_bytes(payload)
    if sha(path) != digest:
        raise ValueError(f"Checksum failed for {path}")
    return path


def build(path, folder):
    from pyarrow.parquet import read_table

    path = fetch(path, SOURCE, REVISION, "wkbk_1009.parquet", DIGEST)
    archives = {
        name: [r["id"] for r in rows(DATA / name)] for name in ARCHIVES
    }
    reserved = set().union(*archives.values())
    index, dropped = {}, Counter()
    for pos, raw in enumerate(read_table(path).to_pylist()):
        if raw["status"] != "proved":
            dropped["status"] += 1
            continue
        item = dict(
            id=raw["id"],
            formal=raw["formal_statement"],
            informal=raw["natural_language_statement"],
            source_row=pos,
        )
        if not all(
            isinstance(x, str) and x.strip()
            for x in (item["formal"], item["informal"], item["id"])
        ):
            dropped["empty"] += 1
            continue
        if item["id"] in index:
            if keys(item) != keys(index[item["id"]]):
                raise ValueError(f"Ambiguous pair for {item['id']}")
            dropped["repeated_id"] += 1
            continue
        index[item["id"]] = item

    test = [index[i] for i in dict.fromkeys(archives["history/comparison.jsonl.gz"])]
    if test != list(rows(HISTORY / "test.jsonl.gz")):
        raise ValueError("Archived test inputs changed")
    for item in index.values():
        item["formal"] = statement(item["formal"])
        if item["id"] == "lean_workbook_plus_63077":
            item["informal"] = (
                "Let p be prime and m an integer. The product mp is the square "
                "of a natural number if and only if it is the square of an integer."
            )
        if item["id"] == "lean_workbook_plus_13305":
            item["informal"] = (
                "For natural numbers x and y, if x + y = 27 and x − y = 1, "
                "then x = 14 and y = 13."
            )
    excluded = [set(x) for x in zip(*(keys(index[i]) for i in reserved))]
    dropped["other_reserved"] = len(reserved) - len(test)
    eligible = []
    review = []
    for item in test:
        issue = structure_issue(item)
        if issue or "@" in item["informal"]:
            review.append(
                {
                    "id": item["id"],
                    "action": "retained_for_replay",
                    "reason": issue or "at_sign",
                }
            )
    for ident in sorted(index, key=lambda i: hashlib.sha256(i.encode()).digest()):
        row = index[ident]
        if ident in reserved:
            continue
        issue = structure_issue(row)
        if issue:
            dropped[issue] += 1
            review.append({"id": ident, "action": "excluded", "reason": issue})
            continue
        if re.search(
            r"https?://|@|[\x00-\x08\x0b\x0c\x0e-\x1f\ufffd]",
            row["formal"] + "\n" + row["informal"],
            re.I,
        ):
            dropped["text_filter"] += 1
            review.append({"id": ident, "action": "excluded", "reason": "text_filter"})
            continue
        if any(k in seen for k, seen in zip(keys(row), excluded)):
            dropped["repeated_text"] += 1
            continue
        for k, seen in zip(keys(row), excluded):
            seen.add(k)
        eligible.append(row)
    edits = {r["id"]: r for r in rows(DATA / "verification.jsonl")}
    for item in test:
        edit = edits[item["id"]]
        if edit.get("statement"):
            item["formal"] = edit["statement"]
        if edit.get("english"):
            item["informal"] = edit["english"]
    split = {"train": eligible[256:], "valid": eligible[:256], "test": test}
    check_splits(split)
    for name, records in split.items():
        write_rows(folder / f"{name}.jsonl", records)
    write_rows(folder / "review.jsonl", review)
    if folder.resolve() != DATA.resolve():
        for name in (*ARCHIVES, *EXTRAS):
            if name != "review.jsonl":
                (folder / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(DATA / name, folder / name)
    print(json.dumps(write_manifest(folder, dropped), indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("cache/wkbk_1009.parquet"))
    parser.add_argument("--out", type=Path, default=DATA)
    args = parser.parse_args()
    build(args.source, args.out)
