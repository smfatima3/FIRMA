"""No downloads. Exercise a tiny, random Qwen2 including real PEFT save/reload."""

import gc
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import torch
from tokenizers import Tokenizer, models, pre_tokenizers
from transformers import PreTrainedTokenizerFast, Qwen2Config, Qwen2ForCausalLM

from firma_model import (
    VARIANTS,
    ComplexityAnalyzer,
    FIRMAConfig,
    FIRMADataset,
    collate,
    load,
)


class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        torch.manual_seed(42)
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        vocab = {
            word: i
            for i, word in enumerate(
                "<pad> <eos> <unk> theorem a b x y = Lean English plus zero identity 0".split()
            )
        }
        raw = Tokenizer(models.WordLevel(vocab=vocab, unk_token="<unk>"))
        raw.pre_tokenizer = pre_tokenizers.Whitespace()
        tok = PreTrainedTokenizerFast(
            tokenizer_object=raw,
            eos_token="<eos>",
            pad_token="<pad>",
            unk_token="<unk>",
        )
        tok.save_pretrained(cls.root)
        base = Qwen2ForCausalLM(
            Qwen2Config(
                vocab_size=len(tok),
                hidden_size=16,
                num_hidden_layers=1,
                num_attention_heads=2,
                num_key_value_heads=2,
                intermediate_size=32,
                max_position_embeddings=128,
                eos_token_id=1,
                bos_token_id=1,
                pad_token_id=0,
            )
        )
        base.save_pretrained(cls.root)
        cls.model, cls.tok = load(
            FIRMAConfig(str(cls.root), max_length=96, width=8, rank=2)
        )
        cls.records = [
            dict(id="1", formal="theorem a x = x", informal="identity"),
            dict(id="2", formal="theorem b y = y", informal="zero plus y"),
        ]
        cls.dataset = FIRMADataset(cls.records, cls.tok, 96)
        cls.batch = collate([cls.dataset[0], cls.dataset[3]], 0)

    @classmethod
    def tearDownClass(cls):
        # Release memory-mapped safetensors before Windows removes the directory.
        del cls.model, cls.tok
        gc.collect()
        cls.tmp.cleanup()

    def test_masking_and_length(self):
        self.assertEqual(len(self.dataset), 4)
        self.assertEqual([r["direction"] for r in self.dataset], [0, 1, 0, 1])
        self.assertTrue(
            (self.batch["labels"][self.batch["attention_mask"] == 0] == -100).all()
        )
        for r in self.dataset:
            self.assertEqual(r["labels"][0], -100)
            self.assertEqual(r["labels"][-1], 1)
        with self.assertRaises(ValueError):
            FIRMADataset(self.records, self.tok, 3)

    def test_word_boundaries(self):
        self.assertEqual(ComplexityAnalyzer.compute_complexity("floor"), 1)
        self.assertEqual(ComplexityAnalyzer.compute_complexity("a or b"), 3)

    def test_gradient_and_checkpoint(self):
        model = self.model.train()
        optimizer = torch.optim.AdamW(
            [p for p in model.parameters() if p.requires_grad], lr=0.001
        )
        loss = model(**self.batch)
        self.assertTrue(torch.isfinite(loss))
        loss.backward()
        for param in (
            model.adapter.router.weight,
            model.adapter.direction.weight,
            model.adapter.attention.in_proj_weight,
        ):
            self.assertGreater(param.grad.abs().sum().item(), 0)
        self.assertTrue(
            any(
                "lora" in name and p.grad is not None and p.grad.abs().sum() > 0
                for name, p in model.named_parameters()
            )
        )
        optimizer.step()
        model.eval()
        path = self.root / "saved"
        model.save(self.tok, path)
        restored, tok = load(checkpoint=path)
        torch.testing.assert_close(model(**self.batch), restored(**self.batch))
        for direction in (0, 1):
            self.assertEqual(
                model.translate(self.tok, "x", direction, 3),
                restored.translate(tok, "x", direction, 3),
            )

    def test_adapter_uses_only_source(self):
        src = self.batch["labels"].eq(-100) & self.batch["attention_mask"].bool()
        x = self.model.base.get_input_embeddings()(self.batch["input_ids"])
        altered = x.clone()
        altered[~src] = 17.0
        adapter = self.model.adapter.eval()

        def adapt(t, variant):
            return adapter(t, src, self.batch["direction"], variant)[0]

        y = adapt(x, "full")
        torch.testing.assert_close(y[src], adapt(altered, "full")[src])
        torch.testing.assert_close(y[~src], x[~src])
        for variant in VARIANTS[1:]:
            self.assertFalse(torch.allclose(y, adapt(x, variant)), variant)
        torch.testing.assert_close(adapt(x, "adapter_off"), x)

    def test_completion_and_errors(self):
        def generate(input_ids, **kwargs):
            return torch.cat([input_ids, torch.tensor([[6, 7]])], dim=1)

        with patch.object(self.model.base, "generate", side_effect=generate):
            self.assertEqual(self.model.translate(self.tok, "a", 0, 2), "x y")
        with patch.object(
            self.model.base, "generate", side_effect=RuntimeError("failed")
        ):
            with self.assertRaisesRegex(RuntimeError, "failed"):
                self.model.translate(self.tok, "a", 1, 2)
        with patch.object(
            self.model.base, "forward", side_effect=RuntimeError("failed")
        ):
            with self.assertRaisesRegex(RuntimeError, "failed"):
                self.model(**self.batch)
