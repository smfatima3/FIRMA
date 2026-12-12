"""Surface-level checks for translations. Never execute generated Lean."""

import re
from collections import Counter

DOMAINS = re.compile(r"[ℕℤℚℝℂ]|\b(?:Nat|Int|Rat|Real|Complex)\b(?!\.)")
ALIASES = dict(zip(("Nat", "Int", "Rat", "Real", "Complex"), "ℕℤℚℝℂ"))
HOLE = re.compile(r"\b(?:sorry|admit|sorryAx)\b")
LOGIC = re.compile(r"[∀∃↔∧∨¬]|<->|/\\|\\/")


def domains(text):
    return {ALIASES.get(t, t) for t in DOMAINS.findall(text)}


def logic(text):
    aliases = {"<->": "↔", "/\\": "∧", "\\/": "∨"}
    return Counter(aliases.get(t, t) for t in LOGIC.findall(text))


def flags(reference, prediction):
    """Return review triggers, never a correctness score or acceptance verdict."""
    if not prediction.strip():
        return ["empty"]
    result = []
    if domains(reference) != domains(prediction):
        result.append("domain_symbols")
    if logic(reference) != logic(prediction):
        result.append("logical_symbols")
    if HOLE.search(prediction):
        result.append("proof_hole")
    if re.search(r"\b(?:sorry|admit)\s+\S", prediction):
        result.append("trailing_text")
    if ":=" not in prediction:
        result.append("missing_body")
    return result


def report(refs, predictions):
    per_id = {r["id"]: flags(r["formal"], predictions[r["id"]]) for r in refs}
    totals = Counter(flag for found in per_id.values() for flag in found)
    return {"counts": dict(sorted(totals.items())), "by_id": per_id}
