"""Shared statement prompts, bidirectional tokenization and right padding."""

import re

import torch
from torch.utils.data import Dataset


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
