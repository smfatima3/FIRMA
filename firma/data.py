"""Canonical paired statements, split checks and release integrity."""

import gzip
import hashlib
import json
import re
import unicodedata
from pathlib import Path

from .diagnostics import HOLE

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
HISTORY = DATA / "history"
SPLITS = ("train", "valid", "test")


def key(text):
    return " ".join(unicodedata.normalize("NFC", text).split())


def keys(record):
    # Only normalize for comparisons. Preserve source spelling and whitespace in files.
    body = re.sub(r"^theorem\s+\S+\s*", "", record["formal"].strip(), count=1)
    return record["id"], key(body), key(record["informal"])


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def statement(text):
    """Convert a workbook declaration to a translation target without a proof body."""
    return re.sub(r"\s*:=\s*by\s+sorry\s*$", "", text).strip()


def structure_issue(row):
    """Conservative delimiter and header screen, not a Lean parser."""
    header = "theorem " + row["id"] + " "
    text = row["formal"].strip()
    if not text.startswith(header) or HOLE.search(text):
        return "header_or_ending"
    statement = text[len(header) :].strip()
    stack = []
    closers = dict(zip("([{⟨⦃", ")]}⟩⦄"))
    colon = None
    for pos, char in enumerate(statement):
        if char in closers:
            stack.append(closers[char])
        elif char in closers.values():
            if not stack or stack.pop() != char:
                return "unbalanced"
        elif not stack and char == ":" and colon is None:
            colon = pos
        elif not stack and colon is None and not char.isspace():
            return "unexpected_header"
    if stack:
        return "unbalanced"
    if colon is None or not statement[colon + 1 :].strip():
        return "missing_type"
    return None


def rows(path):
    opener = gzip.open if Path(path).suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as file:
        for line_number, line in enumerate(file, 1):
            try:
                row = json.loads(line)
                if not isinstance(row, dict):
                    raise ValueError("expected a JSON object")
            except ValueError as error:
                raise ValueError(f"{path}:{line_number}: {error}") from error
            yield row


def write_rows(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as out:
        for item in records:
            print(json.dumps(item, ensure_ascii=False, allow_nan=False), file=out)


def pairs(path):
    records = list(rows(path))
    if not records:
        raise ValueError(f"{path}: empty dataset")
    seen = set()
    for i, row in enumerate(records, 1):
        for field in ("id", "formal", "informal"):
            val = row.get(field)
            if (
                not isinstance(val, str)
                or not val.strip()
                or "\ufffd" in val
                or "\x00" in val
            ):
                raise ValueError(f"{path}:{i}: invalid {field}")
        if row["id"] in seen:
            raise ValueError(f"{path}:{i}: repeated id {row['id']}")
        seen.add(row["id"])
    return records


def check_splits(splits):
    seen = [{}, {}, {}]
    for split, records in splits.items():
        for row in records:
            for name, index, value in zip(
                ("id", "formal", "informal"), seen, keys(row)
            ):
                if value in index:
                    raise ValueError(
                        f"Duplicate {name}: {row['id']} in {split} and {index[value]}"
                    )
                index[value] = split


def validate(folder=DATA):
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    splits = {name: pairs(folder / f"{name}.jsonl") for name in SPLITS}
    check_splits(splits)
    for name, records in splits.items():
        for row in records:
            if HOLE.search(row["formal"]) or (name != "test" and structure_issue(row)):
                raise ValueError(f"{name}: malformed statement {row['id']}")
            if not row["formal"].lstrip().startswith("theorem " + row["id"] + " "):
                raise ValueError(f"{name}: unexpected theorem name for {row['id']}")
    if not {s + ".jsonl" for s in SPLITS} <= manifest["files"].keys():
        raise ValueError("Missing checksum for a split")
    for name, meta in manifest["files"].items():
        path = folder / name
        if sha(path) != meta["sha256"] or sum(1 for _ in rows(path)) != meta["rows"]:
            raise ValueError(f"Manifest mismatch for {name}")
    for r in pairs(folder / "proved.jsonl"):
        if HOLE.search(r["formal"]) or ":= by" not in r["formal"]:
            raise ValueError(f"Incomplete proof for {r['id']}")
    return {name: len(values) for name, values in splits.items()}


if __name__ == "__main__":
    print(json.dumps(validate(), indent=2))
