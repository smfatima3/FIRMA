"""Run training, save, reload and both evaluation paths on CPU with random Qwen3."""

import copy
import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import torch
from tokenizers import Tokenizer, models, pre_tokenizers
from transformers import PreTrainedTokenizerFast, Qwen3Config, Qwen3ForCausalLM

from firma_lean import baseline_comparison_script as comparison
from firma_lean import checkpoint
from firma_lean import evaluate_firma_lean as evaluate
from firma_lean import train_firma_lean as train


class PipelineTests(unittest.TestCase):
    def test_full_test_split(self):
        torch.set_num_threads(1)
        torch.manual_seed(73)
        words = (
            "<unk> <eos> theorem a b x y : = plus equal Lean English to is identity itself"
        ).split()
        words += [f"token{i}" for i in range(64 - len(words))]
        raw = Tokenizer(models.WordLevel(
            vocab={w: i for i, w in enumerate(words)}, unk_token="<unk>"
        ))
        raw.pre_tokenizer = pre_tokenizers.Whitespace()
        tok = PreTrainedTokenizerFast(
            tokenizer_object=raw, eos_token="<eos>", pad_token="<eos>", unk_token="<unk>"
        )
        base = Qwen3ForCausalLM(Qwen3Config(
            vocab_size=64, hidden_size=32, head_dim=8, num_hidden_layers=1,
            num_attention_heads=4, num_key_value_heads=2, intermediate_size=64,
            max_position_embeddings=2048, eos_token_id=1, pad_token_id=1,
            sliding_window=None,
        ))

        def fixture(name, revision, device):
            return copy.deepcopy(base), tok, "fixture-revision"

        with (
            TemporaryDirectory() as tmp,
            patch.object(train, "load_base", fixture),
            patch.object(checkpoint, "load_base", fixture),
            patch.object(evaluate, "load_base", fixture),
            redirect_stdout(io.StringIO()),
        ):
            root = Path(tmp)
            path = str(root / "train")
            train.main([
                "--base", "fixture", "--out", path, "--limit", "2",
                "--batch-size", "2", "--rank", "4", "--max-length", "1024",
            ])
            runs = []
            for tag, options in (
                ("model", ["--checkpoint", path]),
                ("base", ["--base", "fixture"]),
            ):
                evaluate.main([
                    *options, "--out", str(root / tag), "--max-new-tokens", "4",
                ])
                run = comparison.read_run(root / tag)
                self.assertEqual(len(run[1]), 195)
                self.assertEqual(len(run[2]), 195)
                runs.append(run)
            result = comparison.compare(*runs)
            for system in result["runs"]:
                for direction in system["all"].values():
                    self.assertEqual(direction["requested"], 195)
                    self.assertEqual(direction["failed"], 0)
                self.assertEqual(system["all"], system["shared_successes"])


if __name__ == "__main__":
    unittest.main()
