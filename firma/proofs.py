"""Check proved pairs, stored Lean results and the offline explorer."""

import argparse
import hashlib
import json
import re
import subprocess
from collections import Counter

from .data import DATA, HISTORY, ROOT, key, pairs, rows, statement
from .diagnostics import HOLE

LEAN = ROOT / "docs" / "Firma.lean"
ALLOWED = {"propext", "Quot.sound", "Classical.choice"}
BLOCK = re.compile(r"^(theorem (\w+)\b.*?)(?=^#print axioms \2$)", re.M | re.S)
AXIOMS = re.compile(
    r"'(\w+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)"
)


def declarations(text):
    if HOLE.search(text) or re.search(r"\b(?:axiom|unsafe|native_decide)\b", text):
        raise ValueError("Disallowed proof shortcut")
    codes = {name: code.strip() for code, name in BLOCK.findall(text)}
    if not codes or len(codes) != len(re.findall(r"^theorem ", text, re.M)):
        raise ValueError("A theorem is duplicated or missing its axiom report")
    return codes


def check_axioms(results, names):
    if set(results) != set(names):
        raise ValueError("Incomplete or unexpected Lean axiom reports")
    for name, axioms in results.items():
        if not set(axioms) <= ALLOWED:
            raise ValueError(f"Unexpected axiom for {name}")


def check_open(refs, audit):
    """Match each unproved proposition to its recorded Lean type check."""
    record = json.loads((ROOT / "results/statements.json").read_text(encoding="utf-8"))
    text = (ROOT / "docs/Statements.lean").read_text(encoding="utf-8")
    if record["errors"] or hashlib.sha256(text.encode()).hexdigest() != record["sha256"]:
        raise ValueError("Type check record is stale")
    lines = text.splitlines()
    checks = record["comparison_row_by_line"]
    pending = [(r, a) for r, a in zip(refs, audit, strict=True) if a["status"] == "open"]
    if len(pending) != record["checks"] or len(checks) != len(pending):
        raise ValueError("Incomplete statement checks")
    ordered = sorted(checks.items(), key=lambda x: int(x[0]))
    for (ref, item), (start, row) in zip(pending, ordered, strict=True):
        body = ref["formal"].removeprefix("theorem " + ref["id"]).strip()
        depth = 0
        for i, ch in enumerate(body):
            if ch == ":" and not depth:
                break
            depth += int(ch in "([{") - int(ch in ")]}")
        else:
            raise ValueError("Missing proposition")
        binders, goal = body[:i].strip(), body[i + 1:].strip()
        expr = (f"∀ {binders}, " if binders else "") + goal
        expected = f"#check ({expr})".splitlines()
        line = int(start) - 1
        if row != item["row"] or lines[line:line + len(expected)] != expected:
            raise ValueError(f"Changed proposition at comparison row {row}")


def verify(run_lean=False):
    text = LEAN.read_text(encoding="utf-8")
    codes = declarations(text)
    receipt = json.loads((ROOT / "results/lean.json").read_text(encoding="utf-8"))
    if receipt["sha256"] != hashlib.sha256(text.encode()).hexdigest():
        raise ValueError("Proof source changed since Lean verification")
    if receipt["errors"] or receipt["failed_declarations"]:
        raise ValueError("Lean verification failed")
    check_axioms(receipt["axioms"], codes)
    if run_lean:
        run = subprocess.run(
            ["lake", "env", "lean", str(LEAN)], cwd=ROOT, check=True,
            stdout=subprocess.PIPE, encoding="utf-8",
        )
        checked = {n: a.split(", ") if a else [] for n, a in AXIOMS.findall(run.stdout)}
        check_axioms(checked, codes)

    refs = pairs(DATA / "test.jsonl")
    raw = pairs(HISTORY / "test.jsonl.gz")
    audit = list(rows(DATA / "verification.jsonl"))
    proved = {r["id"]: r for r in pairs(DATA / "proved.jsonl")}
    check_open(refs, audit)
    used = []
    for r, original, record in zip(refs, raw, audit, strict=True):
        name = r["id"]
        if name != original["id"] or name != record["id"]:
            raise ValueError("Misaligned audit")
        source = statement(original["formal"])
        if r["formal"] != record.get("statement", source) or HOLE.search(r["formal"]):
            raise ValueError(f"Statement mismatch for {name}")
        if r["informal"] != record.get("english", original["informal"]):
            raise ValueError(f"English mismatch for {name}")
        if name in codes:
            item = proved.pop(name)
            if (item["formal"] != codes[name] or item["informal"] != r["informal"]
                    or item["source_row"] != r["source_row"]
                    or key(codes[name].split(":= by\n  ", 1)[0]) != key(r["formal"])):
                raise ValueError(f"Proof mismatch for {name}")
            if record["status"] == "notation":
                normalized = source.replace(" in Finset.", " ∈ Finset.")
                normalized = normalized.replace("π", "Real.pi").replace(": choose n", ": Nat.choose n")
                if key(normalized) != key(r["formal"]):
                    raise ValueError(f"Change exceeds a notation repair for {name}")
            if record["status"] == "original" and key(r["formal"]) != key(source):
                raise ValueError(f"Changed statement counted as original for {name}")
            if record["status"] not in {"original", "notation", "revised"}:
                raise ValueError(f"Missing proof status for {name}")
            used.append(name)
        elif record["status"] not in {"open", "counterexample"}:
            raise ValueError(f"Unproved statement marked as proved for {name}")
        if record.get("counterexample"):
            used.append(record["counterexample"])
    if proved or sorted(used) != sorted(codes):
        raise ValueError("Orphan or duplicated proof")
    return codes, audit


def payload():
    codes, audit = verify()
    items = {}
    for row in audit:
        name = row["id"]
        items[name] = dict(
            status=row["status"], note=row.get("note"), error=row.get("error"),
            proof=codes.get(name), counter=codes.get(row.get("counterexample")),
            flags=row["flags"],
        )
    return "const reviews = " + json.dumps(
        items, ensure_ascii=False, separators=(",", ":")
    ).replace("<", r"\u003c") + ";\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", action="store_true", help="Recheck the curated file with Lake")
    args = parser.parse_args()
    codes, audit = verify(args.lean)
    print("Local Lean recheck" if args.lean else "Stored Lean results and data integrity")
    print(len(codes), "declarations", dict(Counter(r["status"] for r in audit)))
