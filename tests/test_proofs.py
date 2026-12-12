import gzip
import hashlib
import unittest
from collections import Counter

from firma import proofs, site
from firma.data import DATA, HISTORY, ROOT, pairs, rows, statement
from firma.diagnostics import HOLE, flags, report


class ProofTests(unittest.TestCase):
    def test_proved_pairs(self):
        codes, audit = proofs.verify()
        self.assertEqual(len(audit), 195)
        self.assertEqual(len(codes), len(pairs(DATA / "proved.jsonl")) + 2)
        accepted = {r["id"] for r in audit if r["status"] in ("original", "notation", "revised")}
        self.assertEqual(accepted, {r["id"] for r in pairs(DATA / "proved.jsonl")})
        self.assertEqual(sum("error" in r for r in audit), 47)
        self.assertEqual(Counter(f for r in audit for f in r["flags"])["domain_symbols"], 69)

    def test_cubic_and_counterexamples(self):
        codes, audit = proofs.verify()
        by_row = {r["row"]: r for r in audit}
        source = codes[by_row[28]["id"]]
        self.assertIn("(y₁ y₂ : ℝ)", source)
        self.assertIn("y₁ = y₂ := by", source)
        self.assertIn("¬ Function.Injective", codes[by_row[28]["counterexample"]])
        self.assertIn("Complex.I", codes[by_row[28]["counterexample"]])
        self.assertIn("domain_symbols", by_row[28]["flags"])
        self.assertIn("−3", by_row[165]["note"])
        self.assertNotIn(by_row[165]["id"], codes)
        for row in (28, 12, 69, 172, 13):
            self.assertIn(by_row[row]["id"], codes)

    def test_no_proof_shortcuts(self):
        for token in ("sorry", "admit", "native_decide", "sorryAx"):
            with self.assertRaises(ValueError):
                proofs.declarations(f"theorem t : True := by {token}\n#print axioms t")
        for reports in ({}, {"t": ["sorryAx"]}, {"t": ["my_unproved_claim"]}):
            with self.assertRaises(ValueError):
                proofs.check_axioms(reports, {"t"})

    def test_public_data(self):
        for split in ("train", "valid", "test", "proved"):
            for pair in pairs(DATA / (split + ".jsonl")):
                self.assertIsNone(HOLE.search(pair["formal"]))
        self.assertEqual(statement("theorem t : True   :=  by sorry"), "theorem t : True")
        for name in ("index.html", "page.js", "archive.js", "proofs.js", "Firma.lean", "Statements.lean"):
            self.assertIsNone(HOLE.search((ROOT / "docs" / name).read_text(encoding="utf-8")))

    def test_history_preserved(self):
        digests = {
            "test": "ec8f680de8e0914e2299c92de2c9293b6aeb6878e75a9e2351a22e822e053d10",
            "comparison": "fc3b4bb61226501711ab501a9f5a2ac65e89ed174f65e44de1975d9334ef9496",
        }
        for name, digest in digests.items():
            raw = gzip.decompress((HISTORY / (name + ".jsonl.gz")).read_bytes())
            self.assertEqual(hashlib.sha256(raw).hexdigest(), digest)
        self.assertEqual(len(list(rows(HISTORY / "comparison.jsonl.gz"))), 200)

    def test_offline_proof_payload(self):
        for file, generate in (("proofs.js", proofs.payload), ("archive.js", site.payload)):
            self.assertEqual(generate(), (ROOT / "docs" / file).read_text(encoding="utf-8"))

    def test_open_statement_type_check(self):
        refs = pairs(DATA / "test.jsonl")
        audit = list(rows(DATA / "verification.jsonl"))
        self.assertEqual(sum(r["status"] == "open" for r in audit), 111)
        proofs.check_open(refs, audit)
        example = next(r for r in refs if r["id"] == "lean_workbook_plus_36135")
        self.assertIn("Finset.Icc (2 : ℕ) 1007", example["formal"])
        example["formal"] = example["formal"].replace("(2 : ℕ)", "2")
        with self.assertRaises(ValueError):
            proofs.check_open(refs, audit)

    def test_diagnostics(self):
        ref = "theorem t (x : ℝ) : x = 0 ↔ 0 = x"
        self.assertEqual(flags(ref, ""), ["empty"])
        self.assertIn("logical_symbols", flags(ref, ref.replace("↔", "→")))
        self.assertIn("domain_symbols", flags(ref, ref.replace("ℝ", "ℂ")))
        self.assertNotIn("domain_symbols", flags(ref, ref.replace("ℝ", "Real")))
        result = report([dict(id="t", formal=ref)], {"t": ref + " := by sorry t"})
        self.assertEqual(result["counts"], {"proof_hole": 1, "trailing_text": 1})
