"""Offline regression tests against a real tiny Qwen2 + PEFT model."""

import copy
import math
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import torch
from safetensors.torch import load, save
from tokenizers import Tokenizer, models, pre_tokenizers
from transformers import PreTrainedTokenizerFast, Qwen2Config, Qwen2ForCausalLM

from firma.batches import FIRMADataset, collate
from firma.history import F2I, I2F
from firma_lean import checkpoint
from firma_lean.baseline_comparison_script import compare
from firma_lean.evaluate_firma_lean import evaluate, report, translate
from firma_lean.firma_model_lean import VARIANTS, continuation
from firma_lean.train_firma_lean import epoch, released, select

ROWS = [
    dict(id="x", formal="theorem x : a = a", informal="identity"),
    dict(id="y", formal="theorem y : b = b", informal="b is equal to itself"),
]


def tiny():
    return Qwen2ForCausalLM(Qwen2Config(
        vocab_size=32, hidden_size=32, intermediate_size=64,
        num_hidden_layers=1, num_attention_heads=4, num_key_value_heads=2,
        eos_token_id=1, pad_token_id=1, max_position_embeddings=256,
    ))


def tokenizer():
    words = "<unk> <eos> theorem a b x y : = plus equal Lean English to is identity itself"
    raw = Tokenizer(models.WordLevel(
        vocab={w: i for i, w in enumerate(words.split())}, unk_token="<unk>"
    ))
    raw.pre_tokenizer = pre_tokenizers.Whitespace()
    return PreTrainedTokenizerFast(
        tokenizer_object=raw, eos_token="<eos>", pad_token="<eos>", unk_token="<unk>"
    )


class TrainingTests(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        torch.manual_seed(42)
        self.tok = tokenizer()
        self.ds = FIRMADataset(ROWS, self.tok, 128)
        self.batch = collate([self.ds[0], self.ds[1], self.ds[3]], 1)
        self.base = tiny()
        self.model = checkpoint.wrap(copy.deepcopy(self.base), 4).eval()

    def test_translation_gradients_and_update(self):
        m = self.model
        m.complexity_weight = 0
        before = m.complexity_router.gate[0].weight.detach().clone()
        opt = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=0)
        self.assertTrue(math.isfinite(epoch(m, [self.batch], opt)))
        for module in (
            m.proof_encoder.self_attention, m.proof_encoder.state_transition,
            m.proof_encoder.tactic_encoder, m.direction_embeddings,
            m.complexity_router.gate, m.complexity_router.complexity_classifier,
            *m.complexity_router.level_transforms,
        ):
            grads = [p.grad for p in module.parameters()]
            self.assertTrue(all(g is not None and torch.isfinite(g).all() for g in grads))
            self.assertGreater(sum(g.abs().sum().item() for g in grads), 0)
        self.assertFalse(torch.equal(m.complexity_router.gate[0].weight, before))
        m.eval()
        full = m(**self.batch)["logits"]
        with m.base_model.disable_adapter():
            self.assertFalse(torch.equal(full, m(**self.batch)["logits"]))

    def test_components_change_translation(self):
        m = self.model
        full = m(**self.batch)["logits"]
        idx = self.batch["labels"].ne(-100)[:, 1:]
        for variant in VARIANTS[1:]:
            result = m(**self.batch, variant=variant)["logits"]
            self.assertFalse(torch.equal(full[:, :-1][idx], result[:, :-1][idx]), variant)
        reversed_batch = {**self.batch, "direction": 1 - self.batch["direction"]}
        self.assertFalse(torch.equal(full, m(**reversed_batch)["logits"]))

    def test_no_target_or_auxiliary_label_leakage(self):
        b = self.batch
        changed = {k: v.clone() for k, v in b.items()}
        changed["complexity"] = (b["complexity"] + 1) % 4
        target = b["labels"].ne(-100)
        changed["input_ids"][target] = 25
        changed["labels"][target] = 25
        a = self.model(**b)
        z = self.model(**changed)
        torch.testing.assert_close(a["complexity_logits"], z["complexity_logits"])
        src = ~target & b["attention_mask"].bool()
        torch.testing.assert_close(a["logits"][src], z["logits"][src])
        single = self.model(**collate([self.ds[1]], 1))
        end = len(self.ds[1]["input_ids"])
        torch.testing.assert_close(single["logits"][0], a["logits"][1, :end])

    def test_masks_eos_and_limits(self):
        b = self.batch
        pad = b["attention_mask"].eq(0)
        self.assertTrue(pad.any())
        self.assertTrue(b["labels"][pad].eq(-100).all())
        self.assertEqual(b["labels"].eq(1).sum().item(), 3)
        self.assertEqual([e["direction"] for e in self.ds], [0, 1, 0, 1])
        for e in self.ds:
            self.assertEqual(e["labels"][0], -100)
            self.assertEqual(e["labels"][-1], 1)
        with self.assertRaises(ValueError):
            FIRMADataset(ROWS, self.tok, 3)
        mixed = FIRMADataset([ROWS[0], {**ROWS[1], "informal": "b " * 200}], self.tok, 64)
        self.assertEqual((len(mixed), mixed.excluded), (2, ["y"]))
        for bad in (torch.full_like(b["labels"], -100), b["labels"].masked_fill(pad, 1)):
            with self.assertRaises(ValueError):
                self.model(**{**b, "labels": bad})

    def test_cached_decoding_matches_teacher_forcing(self):
        m = self.model
        for i in (0, 1):
            sample = self.ds[i]
            width = next(j for j, x in enumerate(sample["labels"]) if x != -100)
            ids = torch.tensor([sample["input_ids"][:width]])
            direction = torch.tensor([i])
            captured = []
            handle = m.base_model.get_base_model().register_forward_hook(
                lambda module, args, out: captured.append(out.logits[0, -1].clone())
            )
            try:
                answer = m.generate(ids, direction, 2, 32, 1)  # EOS outside fixture vocabulary
            finally:
                handle.remove()
            self.assertEqual(len(captured), 2)
            sequence = torch.cat([ids, answer[None]], dim=1)
            labels = sequence.clone()
            labels[:, :width] = -100
            forced = m(sequence, torch.ones_like(sequence), labels, direction)
            logits = forced["logits"][0, width - 1:width + 1]
            torch.testing.assert_close(logits, torch.stack(captured), atol=1e-5, rtol=1e-4)
            self.assertTrue(torch.equal(logits.argmax(-1), answer))

    def test_checkpoint_roundtrip_and_corruption(self):
        m = self.model
        epoch(m, [self.batch], torch.optim.AdamW(m.parameters(), lr=1e-3))
        m.eval()
        meta = dict(
            format=checkpoint.FORMAT, base="fixture", revision="abc", splits={"test": "1"},
            rank=4, tokenizer_sha256=checkpoint.fingerprint(self.tok),
        )
        with TemporaryDirectory() as tmp, patch.object(
            checkpoint, "load_base", return_value=(self.base, self.tok, "abc")
        ):
            path = Path(tmp)
            checkpoint.write_checkpoint(path, m, meta)
            torch.manual_seed(123)
            restored, _, _ = checkpoint.reload_model(path, meta["splits"], "cpu")
            torch.testing.assert_close(m(**self.batch)["logits"], restored(**self.batch)["logits"])
            ids = torch.tensor([[2, 4, 5]])
            args = (ids, torch.tensor([0]), 3, 1, 1)
            self.assertTrue(torch.equal(m.generate(*args), restored.generate(*args)))
            with self.assertRaises(ValueError):
                checkpoint.reload_model(path, {}, "cpu")
            contents = load(checkpoint.serialize(m))
            contents.pop(next(k for k in contents if "lora_" in k))
            with self.assertRaises(ValueError):
                checkpoint.restore(m, save(contents))
            (path / "weights.safetensors").write_bytes(b"broken")
            with self.assertRaises(ValueError):
                checkpoint.reload_model(path, meta["splits"], "cpu")

    def test_forward_errors_stop_training(self):
        with patch.object(self.model.base_model, "forward", side_effect=RuntimeError("failed")):
            with self.assertRaisesRegex(RuntimeError, "failed"):
                self.model(**self.batch)
        with torch.no_grad():
            self.model.direction_embeddings.weight.fill_(float("nan"))
        with self.assertRaises(FloatingPointError):
            self.model(**self.batch)

    def test_no_echo_or_synthetic_outputs(self):
        ids = torch.tensor([[2, 3]])
        with patch.object(self.base, "generate", return_value=torch.tensor([[2, 3, 2, 3]])):
            self.assertEqual(continuation(self.base, ids, 2, 1, 1).tolist(), [2, 3])
        for result in (ids, torch.tensor([[3, 2, 4]])):
            with patch.object(self.base, "generate", return_value=result):
                with self.assertRaises(RuntimeError):
                    continuation(self.base, ids, 2, 1, 1)
        with patch.object(self.model.base_model, "generate", side_effect=RuntimeError("boom")):
            with self.assertRaisesRegex(RuntimeError, "boom"):
                translate(self.model, self.tok, "a   b", 0, 3)
        with patch.object(self.model, "generate", return_value=torch.tensor([5, 6])):
            self.assertEqual(translate(self.model, self.tok, "a   b", 0, 3), "x y")
        with patch.object(self.model, "generate", return_value=torch.tensor([1])):
            with self.assertRaisesRegex(ValueError, "Empty decoded"):
                translate(self.model, self.tok, "x", 1, 3)


class ProtocolTests(unittest.TestCase):
    def test_archived_phase1(self):
        from firma_lean.phase1 import audit

        result = audit()
        self.assertEqual(result["training_matches"]["selected"], 182)
        self.assertEqual(len(result["archived_baselines"]), 3)

    def test_split_before_cap(self):
        rows = [dict(id=str(i), formal=f"theorem t{i} : {i} = {i}", informal=f"example {i}")
                for i in range(1000)]
        splits = dict(train=rows[:900], valid=rows[900:950], test=rows[950:])
        train = {r["id"] for r in select(splits, 900)["train"]}
        for name in ("valid", "test"):
            ids = {r["id"] for r in select(splits, 25)[name]}
            self.assertEqual((len(ids), len(ids & train)), (25, 0))
        shuffled = {k: v[::-1] for k, v in splits.items()}
        self.assertFalse(train & {r["id"] for r in select(shuffled)["test"]})
        for edit in ({"id": "0"}, {"formal": "theorem rename : 0 = 0"}, {"informal": "example    0"}):
            # Duplicates outside a selected cap must still stop training.
            bad = copy.deepcopy(splits)
            bad["test"][-1].update(edit)
            with self.assertRaises(ValueError):
                select(bad, 1)

    def test_actual_release(self):
        splits, _ = released()
        self.assertEqual([len(splits[s]) for s in ("train", "valid", "test")], [9511, 256, 195])
        self.assertEqual(len(list(evaluate(splits["test"], lambda text, d: "answer"))), 195)
        with patch("firma_lean.train_firma_lean.DATA", Path("nonexistent-firma-input")):
            with self.assertRaises(FileNotFoundError):
                released()

    def test_errors_and_proof_status(self):
        def predict(text, direction):
            if direction == 0:
                raise RuntimeError("generation failed")
            return "theorem misleading : False := by trivial"

        preds = list(evaluate(ROWS, predict))
        self.assertEqual([row[F2I] for row in preds], [None, None])
        self.assertTrue(all(r["proof_status"] == "unchecked" for r in preds))
        self.assertEqual(report(ROWS, preds)[F2I]["failed"], 2)
        preds = list(evaluate(ROWS, lambda text, d: "   "))
        self.assertEqual(report(ROWS, preds)[I2F]["answered"], 0)
        hole = list(evaluate(ROWS, lambda text, d: "theorem x : False := by " + "admit"))
        self.assertIn("proof_hole", hole[0]["review"])

    def test_comparison_and_failure_denominators(self):
        meta = dict(system="test", protocol=dict(max_new_tokens=3))
        preds = list(evaluate(ROWS, lambda text, d: "a b x y"))
        left = meta, ROWS, preds
        other = copy.deepcopy(preds[::-1])
        other[0][F2I] = None
        other[0]["errors"][F2I] = "empty"
        result = compare(left, (meta, ROWS[::-1], other))
        right = result["runs"][1]
        self.assertEqual(right["all"][F2I]["requested"], 2)
        self.assertEqual(right["all"][F2I]["failed"], 1)
        self.assertEqual(right["shared_successes"][F2I]["requested"], 1)
        self.assertEqual(right["shared_successes"][I2F]["requested"], 2)
        for bad in (preds[:1], [preds[0], preds[0]], [{**preds[0], I2F: ""}, preds[1]]):
            with self.assertRaises(ValueError):
                compare(left, (meta, ROWS, bad))
        with self.assertRaises(ValueError):
            compare(left, ({**meta, "protocol": {}}, ROWS, preds))
        with self.assertRaises(ValueError):
            compare(left, (meta, [{**ROWS[0], "formal": "changed"}, ROWS[1]], preds))


if __name__ == "__main__":
    unittest.main()
