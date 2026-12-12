import json
import unittest
from collections import Counter
from pathlib import Path
from statistics import fmean
from tempfile import TemporaryDirectory

from firma.data import DATA, HISTORY, ROOT, check_splits, pairs, rows, validate, write_rows
from firma.legacy import decode_legacy
from firma.score import F2I, I2F, archive, extract, fresh, metrics


class DataTests(unittest.TestCase):
    def test_offline_page_matches_archive(self):
        from firma.site import payload

        self.assertEqual(
            payload(), (ROOT / "docs/archive.js").read_text(encoding="utf-8")
        )
        for name in ("test.jsonl", "LICENSE-Apache-2.0.txt"):
            self.assertEqual(
                (DATA / name).read_bytes(), (ROOT / "docs" / name).read_bytes()
            )

    def test_all_splits_and_checksums(self):
        self.assertEqual(validate(), {"train": 9511, "valid": 256, "test": 195})
        reserved = {
            r["id"]
            for name in ("comparison", "ablation", "additional")
            for r in rows(HISTORY / "comparison.jsonl.gz" if name == "comparison" else DATA / f"{name}.jsonl")
        }
        self.assertEqual(len(reserved), 258)
        for split in ("train", "valid"):
            self.assertFalse(
                reserved.intersection(r["id"] for r in rows(DATA / f"{split}.jsonl"))
            )

    def test_missing_and_invalid(self):
        with TemporaryDirectory() as d:
            p = Path(d) / "bad.jsonl"
            with self.assertRaises(FileNotFoundError):
                pairs(p)
            for content in (
                "",
                "[]",
                "{",
                "{}",
                '{"id":"1","formal":"x","informal":" "}',
            ):
                p.write_text(content, encoding="utf-8")
                with self.assertRaises(ValueError):
                    pairs(p)

    def test_statement_screen(self):
        from firma.data import structure_issue

        cases = [
            ("(n : ℕ) : n = n", None),
            ("(n : ℕ) n = n", "unexpected_header"),
            ("(n : ℕ) : n = (n", "unbalanced"),
            ("(n : ℕ)", "missing_type"),
            ("n = n", "unexpected_header"),
        ]
        for text, expected in cases:
            self.assertEqual(
                structure_issue({"id": "t", "formal": f"theorem t {text}"}),
                expected,
            )
        flags = [
            r
            for r in rows(DATA / "review.jsonl")
            if r["action"] == "retained_for_replay"
        ]
        self.assertEqual(
            {r["id"] for r in flags},
            {"lean_workbook_plus_43618", "lean_workbook_plus_62586"},
        )

    def test_overlap_after_renaming(self):
        a = dict(id="A", formal="theorem a :  x = x", informal="identity")
        b = dict(id="B", formal="theorem b : x = x", informal="different")
        with self.assertRaisesRegex(ValueError, "Duplicate formal"):
            check_splits({"train": [a], "test": [b]})

    def test_unicode(self):
        s = "∀ n : ℕ, 𝓝 n = 𝓝 n\nwith ∃ and \\frac"
        self.assertEqual(decode_legacy(json.dumps(s)[1:-1]), s)
        with TemporaryDirectory() as d:
            p = Path(d) / "x.jsonl"
            write_rows(p, [dict(id="test", formal=s, informal="é")])
            self.assertEqual(pairs(p)[0]["formal"], s)

    def test_legacy_map(self):
        mapping = list(rows(DATA / "legacy-map.jsonl"))
        self.assertEqual([r["row"] for r in mapping], list(range(1, 703)))
        self.assertEqual(
            Counter(r["status"] for r in mapping),
            dict(selected=182, repeated=175, conflict=337, unresolved=8),
        )
        self.assertEqual(
            len({m["source"] for m in mapping if m["status"] == "selected"}), 182
        )

    def test_ablation(self):
        a = list(rows(DATA / "ablation.jsonl"))
        self.assertEqual(len(a), 50)
        self.assertEqual(len(set(r["id"] for r in a)), 33)
        self.assertAlmostEqual(
            fmean(r["archived_scores"]["FIRMA-Full"] for r in a), 0.343, places=3
        )


class ScoreTests(unittest.TestCase):
    def test_replay(self):
        computed = archive()
        committed = json.loads(
            (ROOT / "results/rescore.json").read_text(encoding="utf-8")
        )
        for model, score in zip(
            ("FIRMA", "BFS-Prover-V1-7B", "REAL-Prover"), (0.304, 0.081, 0.005)
        ):
            for group in ("stored", "raw_rescore", "completion_only", "first_per_id"):
                for field, value in computed[model][group].items():
                    self.assertAlmostEqual(
                        value, committed[model][group][field], places=10
                    )
                    if group == "stored":
                        self.assertAlmostEqual(
                            value, computed[model]["raw_rescore"][field], places=10
                        )
            self.assertAlmostEqual(
                computed[model]["stored"]["overall"], score, places=3
            )
        self.assertEqual(
            computed["REAL-Prover"]["empty_completions"], {F2I: 186, I2F: 188}
        )
        self.assertAlmostEqual(
            computed["FIRMA"]["completion_only"]["overall"], 0.475968, places=6
        )
        self.assertEqual(computed["FIRMA"]["first_per_id"]["n"], 195)

    def test_exact_empty_and_short(self):
        self.assertEqual(metrics("a b c d", ""), (0, 0))
        self.assertAlmostEqual(metrics("a b c d", "a b c d")[0], 1.0)
        self.assertEqual(metrics("x", "x"), (0, 1))

    def test_prefix_checks(self):
        self.assertEqual(extract("A\nTranslate to natural language:\nB", "A", F2I), "B")
        for text in ("B", "C\nTranslate to natural language:\nB"):
            with self.assertRaises(ValueError):
                extract(text, "A", F2I)

    def test_id_join(self):
        ref = pairs(DATA / "test.jsonl")[:2]
        pred = [{"id": r["id"], F2I: r["informal"], I2F: r["formal"]} for r in ref]
        self.assertEqual(fresh(ref, pred), fresh(ref, pred[::-1]))
        for invalid in [[], pred[:1], pred * 2, pred + [dict(id="extra")]]:
            with self.assertRaises(ValueError):
                fresh(ref, invalid)
