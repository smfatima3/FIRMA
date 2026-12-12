"""Build the offline viewer from release pairs and historical predictions."""

import json
import re
import shutil

from .data import DATA, HISTORY, ROOT, pairs, rows, validate
from .diagnostics import HOLE, flags
from .history import F2I, I2F, cleaned
from .proofs import payload as proof_payload


def visible(text):
    """Show only the proposed statement before an unfinished proof or trailing noise."""
    result = re.split(r"\s*:=?\s*by\s+sorry\b", text, maxsplit=1)[0].strip()
    if HOLE.search(result):
        raise ValueError("Unexpected placeholder in display text")
    return result


def payload():
    refs = pairs(DATA / "test.jsonl")
    history = pairs(HISTORY / "test.jsonl.gz")
    first = {}
    for r in rows(HISTORY / "comparison.jsonl.gz"):
        first.setdefault(r["id"], r)
    audit = list(rows(DATA / "verification.jsonl"))
    examples = []
    for ref, original, review in zip(refs, history, audit, strict=True):
        r = first[ref["id"]]
        pred = cleaned(r, original, "FIRMA")
        if (ref["id"] != original["id"] or review["id"] != ref["id"]
                or review["row"] != r["row"]
                or review["flags"] != flags(original["formal"], pred[I2F])):
            raise ValueError("Review and archive are out of sync")
        examples.append(dict(**ref, row=r["row"], oldEnglish=original["informal"],
                             oldLean=visible(original["formal"]), f2i=visible(pred[F2I]),
                             i2f=visible(pred[I2F])))
    return (
        "const examples = "
        + json.dumps(examples, ensure_ascii=False, separators=(",", ":")).replace(
            "<", r"\u003c"
        )
        + ";\n"
    )


if __name__ == "__main__":
    validate()
    for name in ("test.jsonl", "LICENSE-Apache-2.0.txt"):
        shutil.copyfile(DATA / name, ROOT / "docs" / name)
    for name, script in (("archive.js", payload()), ("proofs.js", proof_payload())):
        (ROOT / "docs" / name).write_text(script, encoding="utf-8", newline="\n")
