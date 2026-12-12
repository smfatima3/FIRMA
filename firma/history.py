"""Exact recovery of the paper model continuations for replay."""

from .data import key

F2I, I2F = "formal_to_informal", "informal_to_formal"
MARKERS = {F2I: "Translate to natural language:", I2F: "Translate to Lean theorem:"}


def extract(text, source, direction):
    """Recover a continuation only when the source and delimiter both match."""
    prefix, marker, tail = text.partition(MARKERS[direction])
    if not marker or key(prefix) != key(source):
        raise ValueError("Could not isolate the generated continuation")
    return tail.strip()


def cleaned(record, ref, model):
    pred = record["models"][model]
    if model != "FIRMA":
        return {d: pred[d].strip() for d in MARKERS}
    result = {}
    for direction, source in [(F2I, "formal"), (I2F, "informal")]:
        if (
            ref["id"] == "lean_workbook_plus_80237"
            and direction == I2F
            and MARKERS[I2F] not in pred[direction]
        ):
            # Truncated before the separator. No identifiable continuation.
            result[direction] = ""
        else:
            result[direction] = extract(pred[direction], ref[source], direction)
    return result
