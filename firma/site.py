"""Build a compact offline archive viewer. No network requests or live inference."""

import json
import shutil

from .data import DATA, ROOT, pairs, rows, validate
from .score import F2I, I2F, cleaned


def payload():
    validate()
    refs = pairs(DATA / "test.jsonl")
    archive = list(rows(DATA / "comparison.jsonl"))
    first = {}
    for r in archive:
        first.setdefault(r["id"], r)
    examples = []
    for ref in refs:
        r = first[ref["id"]]
        pred = cleaned(r, ref, "FIRMA")
        examples.append(dict(**ref, row=r["row"], f2i=pred[F2I], i2f=pred[I2F]))
    return (
        "const examples = "
        + json.dumps(examples, ensure_ascii=False, separators=(",", ":")).replace(
            "<", r"\u003c"
        )
        + ";\n"
    )


if __name__ == "__main__":
    for name in ("test.jsonl", "LICENSE-Apache-2.0.txt"):
        shutil.copyfile(DATA / name, ROOT / "docs" / name)
    (ROOT / "docs/archive.js").write_text(payload(), encoding="utf-8", newline="\n")
