"""Trainable FIRMA reconstruction for causal Qwen models.

A source-only adapter is shared by training and decoding. This is a new
implementation, not a loader for the missing 2025 custom checkpoints.
"""

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

import torch
from peft import LoraConfig, PeftModel, get_peft_model, prepare_model_for_kbit_training
from safetensors.torch import load_file, save_file
from torch import nn
from torch.utils.data import Dataset
from transformers import AutoModelForCausalLM, AutoTokenizer

VARIANTS = ("full", "no_attention", "no_router", "no_direction", "adapter_off")


@dataclass
class FIRMAConfig:
    base_model: str
    max_length: int = 512
    width: int = 64
    rank: int = 16
    complexity_weight: float = 0.05
    four_bit: bool = False


class ComplexityAnalyzer:
    """Four weak lexical categories. These are not proof difficulty labels."""

    indicators = (
        r"[⊢⊨∫∂]|\b(?:proves|models|integral)\b",
        r"[∧∨→⇒↔]|\b(?:and|or|implies)\b",
        r"[∀∃∈]|\b(?:for all|exists|in)\b",
    )

    @classmethod
    def compute_complexity(cls, text):
        for level, pattern in zip((4, 3, 2), cls.indicators):
            if re.search(pattern, text, re.I):
                return level
        return 1


def prompt(source, direction):
    if direction == 0:
        return f"Translate the Lean statement into English.\nLean: {source}\nEnglish:\n"
    if direction == 1:
        return f"Translate the English statement into Lean.\nEnglish: {source}\nLean:\n"
    raise ValueError("Expected direction 0 or 1")


def encode(tokenizer, text):
    return tokenizer.encode(text, add_special_tokens=False)


class FIRMADataset(Dataset):
    """Keep both directions or exclude the entire pair, without target truncation."""

    def __init__(self, records, tokenizer, max_length):
        self.examples = []
        self.excluded = []
        for row in records:
            both = []
            for direction in (0, 1):
                src, tgt = row["formal"], row["informal"]
                if direction == 1:
                    src, tgt = tgt, src
                prefix = encode(tokenizer, prompt(src, direction))
                answer = encode(tokenizer, tgt)
                if not prefix or not answer:
                    raise ValueError(f"Empty token sequence in {row['id']}")
                answer.append(tokenizer.eos_token_id)
                both.append(
                    dict(
                        input_ids=prefix + answer,
                        labels=[-100] * len(prefix) + answer,
                        direction=direction,
                        complexity=ComplexityAnalyzer.compute_complexity(src) - 1,
                    )
                )
            if max(len(x["input_ids"]) for x in both) > max_length:
                self.excluded.append(row["id"])
            else:
                self.examples.extend(both)
        if not self.examples:
            raise ValueError("No complete training pairs fit the token budget")

    def __len__(self):
        return len(self.examples)

    def __getitem__(self, index):
        return self.examples[index]


def collate(batch, pad_id):
    width = max(len(b["input_ids"]) for b in batch)

    def pad(field, value):
        return torch.tensor(
            [r[field] + [value] * (width - len(r[field])) for r in batch]
        )

    return dict(
        input_ids=pad("input_ids", pad_id),
        labels=pad("labels", -100),
        attention_mask=torch.tensor(
            [
                [1] * len(r["input_ids"]) + [0] * (width - len(r["input_ids"]))
                for r in batch
            ]
        ),
        direction=torch.tensor([r["direction"] for r in batch]),
        complexity=torch.tensor([r["complexity"] for r in batch]),
    )


class SourceAdapter(nn.Module):
    def __init__(self, hidden, width):
        super().__init__()
        self.project = nn.Sequential(nn.LayerNorm(hidden), nn.Linear(hidden, width))
        self.direction = nn.Embedding(2, width)
        self.attention = nn.MultiheadAttention(width, 4, batch_first=True)
        self.norm = nn.LayerNorm(width)
        self.router = nn.Linear(width, 4)
        self.experts = nn.ModuleList(
            nn.Sequential(nn.Linear(width, width), nn.GELU(), nn.Linear(width, width))
            for _ in range(4)
        )
        self.out = nn.Linear(width, hidden, bias=False)

    def forward(self, embeddings, source, direction, variant):
        if variant not in VARIANTS:
            raise ValueError(variant)
        if variant == "adapter_off":
            return embeddings, None
        # Right-padded inputs. The router only sees prompt tokens, even in teacher forcing.
        size = int(source.sum(1).max())
        mask = source[:, :size]
        x = self.project(embeddings[:, :size].float())
        if variant != "no_direction":
            x = x + self.direction(direction)[:, None, :]
        if variant != "no_attention":
            causal = torch.ones(size, size, device=x.device, dtype=torch.bool).triu(1)
            x = (
                x
                + self.attention(
                    x,
                    x,
                    x,
                    attn_mask=causal,
                    key_padding_mask=~mask,
                    need_weights=False,
                )[0]
            )
        x = self.norm(x)
        logits = None
        if variant != "no_router":
            logits = self.router(
                (x * mask.unsqueeze(-1)).sum(1) / mask.sum(1, keepdim=True)
            )
            weights = logits.softmax(-1)
            x = x + sum(
                weights[:, i, None, None] * expert(x)
                for i, expert in enumerate(self.experts)
            )
        # Scale residuals by the base embedding RMS, leaving all target and pad tokens untouched.
        head = embeddings[:, :size]
        delta = self.out(x) * head.float().square().mean(-1, keepdim=True).sqrt()
        head = head + (delta * mask.unsqueeze(-1)).to(head.dtype)
        return torch.cat((head, embeddings[:, size:]), dim=1), logits


class FIRMA(nn.Module):
    def __init__(self, base, config):
        super().__init__()
        self.base = base
        self.settings = config
        self.adapter = SourceAdapter(base.config.hidden_size, config.width).to(
            self.device
        )

    @property
    def device(self):
        return self.base.get_input_embeddings().weight.device

    def forward(
        self, input_ids, attention_mask, labels, direction, complexity, variant="full"
    ):
        source = attention_mask.bool() & labels.eq(-100)
        if not source.any(1).all() or not labels.ne(-100).any(1).all():
            raise ValueError("Each sample needs prompt and answer tokens")
        x, logits = self.adapter(
            self.base.get_input_embeddings()(input_ids), source, direction, variant
        )
        loss = self.base(
            inputs_embeds=x,
            attention_mask=attention_mask,
            labels=labels,
            use_cache=False,
        ).loss
        if logits is not None:
            loss = loss + self.settings.complexity_weight * nn.functional.cross_entropy(
                logits, complexity
            )
        if not torch.isfinite(loss):
            raise FloatingPointError("Non-finite loss")
        return loss

    @torch.inference_mode()
    def translate(self, tokenizer, text, direction, max_new_tokens=128, variant="full"):
        self.eval()
        if not text.strip() or max_new_tokens < 1:
            raise ValueError(
                "Provide a nonempty source and a positive generation length"
            )
        ids = torch.tensor(
            [encode(tokenizer, prompt(text, direction))], device=self.device
        )
        if ids.shape[1] + max_new_tokens > self.base.config.max_position_embeddings:
            raise ValueError("Input and generation budget exceed the context window")
        mask = torch.ones_like(ids)
        emb, _ = self.adapter(
            self.base.get_input_embeddings()(ids),
            mask.bool(),
            torch.tensor([direction], device=self.device),
            variant,
        )
        generated = self.base.generate(
            input_ids=ids,
            inputs_embeds=emb,
            attention_mask=mask,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            pad_token_id=tokenizer.pad_token_id,
            use_cache=True,
        )
        if not torch.equal(generated[:, : ids.shape[1]], ids):
            raise RuntimeError("Unexpected causal generation format")
        return tokenizer.decode(
            generated[0, ids.shape[1] :], skip_special_tokens=True
        ).strip()

    def save(self, tokenizer, path):
        path = Path(path)
        path.mkdir(parents=True, exist_ok=True)
        self.base.save_pretrained(path / "lora", safe_serialization=True)
        tokenizer.save_pretrained(path / "tokenizer")
        save_file(self.adapter.state_dict(), str(path / "source.safetensors"))
        (path / "firma.json").write_text(
            json.dumps(asdict(self.settings), indent=2), encoding="utf-8"
        )


def load(config=None, checkpoint=None, device="cpu", base_override=None):
    if checkpoint is not None:
        checkpoint = Path(checkpoint)
        config = FIRMAConfig(
            **json.loads((checkpoint / "firma.json").read_text(encoding="utf-8"))
        )
    if config is None:
        raise ValueError("Provide a configuration or checkpoint")
    name = base_override or config.base_model
    tokenizer = AutoTokenizer.from_pretrained(
        checkpoint / "tokenizer" if checkpoint else name
    )
    if tokenizer.eos_token_id is None:
        raise ValueError("An EOS token is required")
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    options = {"use_safetensors": True}
    if config.four_bit:
        if not device.startswith("cuda") or not torch.cuda.is_available():
            raise ValueError("4-bit training requires CUDA and bitsandbytes")
        from transformers import BitsAndBytesConfig

        options.update(
            device_map={"": device},
            quantization_config=BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_use_double_quant=True,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_compute_dtype=torch.float16,
            ),
        )
    base = AutoModelForCausalLM.from_pretrained(name, **options)
    if not config.four_bit:
        base.to(device)
    if checkpoint:
        base = PeftModel.from_pretrained(base, checkpoint / "lora")
    else:
        if config.four_bit:
            base = prepare_model_for_kbit_training(
                base, use_gradient_checkpointing=False
            )
        base = get_peft_model(
            base,
            LoraConfig(
                task_type="CAUSAL_LM",
                r=config.rank,
                lora_alpha=2 * config.rank,
                lora_dropout=0.1,
                target_modules=[
                    "q_proj",
                    "k_proj",
                    "v_proj",
                    "o_proj",
                    "gate_proj",
                    "up_proj",
                    "down_proj",
                ],
            ),
        )
    model = FIRMA(base, config)
    if checkpoint:
        model.adapter.load_state_dict(load_file(str(checkpoint / "source.safetensors")))
        model.eval()
    return model, tokenizer
