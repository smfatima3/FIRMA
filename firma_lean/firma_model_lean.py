"""Repair of legacy/submission/firma_model_lean.py for statement translation.

Keep the original attention, tactic MLP, bidirectional GRU and soft expert
mixture. The entire bidirectional computation is confined to the known prompt.
"""

import torch
from torch import nn
from torch.nn import functional as F

VARIANTS = ("full", "no_encoder", "no_router", "no_direction", "adapter_off")


class ProofStructureEncoder(nn.Module):
    """The submission's sequence encoder. Inputs here are statement prompts."""

    def __init__(self, hidden_size, num_heads):
        super().__init__()
        self.self_attention = nn.MultiheadAttention(
            hidden_size, num_heads, dropout=0.1, batch_first=True
        )
        self.tactic_encoder = nn.Sequential(
            nn.Linear(hidden_size, 2 * hidden_size),
            nn.GELU(),
            nn.Dropout(0.1),
            nn.Linear(2 * hidden_size, hidden_size),
        )
        self.state_transition = nn.GRU(
            hidden_size, hidden_size // 2, num_layers=2,
            batch_first=True, bidirectional=True, dropout=0.1,
        )
        self.layer_norm = nn.LayerNorm(hidden_size)

    def forward(self, x, mask):
        attended, _ = self.self_attention(
            x, x, x, key_padding_mask=~mask, need_weights=False
        )
        packed = nn.utils.rnn.pack_padded_sequence(
            self.tactic_encoder(attended), mask.sum(1).cpu(),
            batch_first=True, enforce_sorted=False,
        )
        states, _ = self.state_transition(packed)
        features, _ = nn.utils.rnn.pad_packed_sequence(
            states, batch_first=True, total_length=x.size(1)
        )
        return self.layer_norm(features + x)


class ComplexityRouter(nn.Module):
    def __init__(self, hidden_size, num_levels=4):
        super().__init__()
        self.complexity_classifier = nn.Sequential(
            nn.Linear(hidden_size, hidden_size // 2), nn.ReLU(), nn.Dropout(0.1),
            nn.Linear(hidden_size // 2, num_levels),
        )
        self.level_transforms = nn.ModuleList(
            nn.Sequential(
                nn.Linear(hidden_size, hidden_size), nn.LayerNorm(hidden_size),
                nn.GELU(), nn.Dropout(0.05),
            )
            for _ in range(num_levels)
        )
        self.gate = nn.Sequential(nn.Linear(2 * hidden_size, hidden_size), nn.Sigmoid())

    def forward(self, states, mask):
        pooled = (states * mask.unsqueeze(-1)).sum(1) / mask.sum(1, keepdim=True)
        logits = self.complexity_classifier(pooled)
        weights = logits.softmax(-1)
        transformed = sum(
            weights[:, i, None, None] * expert(states)
            for i, expert in enumerate(self.level_transforms)
        )
        gate = self.gate(torch.cat([states, transformed], dim=-1))
        return gate * transformed + (1 - gate) * states, logits


class FIRMA(nn.Module):
    def __init__(self, base_model, complexity_weight=0.1):
        super().__init__()
        self.base_model = base_model
        hidden = base_model.config.hidden_size
        if hidden % 2:
            raise ValueError("The bidirectional GRU requires an even hidden size")
        heads = next(h for h in (16, 12, 8, 6, 4, 2, 1) if hidden % h == 0 and
                     (hidden // h >= 32 or h == 1))
        self.proof_encoder = ProofStructureEncoder(hidden, heads)
        self.complexity_router = ComplexityRouter(hidden)
        self.direction_embeddings = nn.Embedding(2, hidden)
        nn.init.normal_(self.direction_embeddings.weight, std=0.02)
        self.complexity_weight = complexity_weight

    @property
    def device(self):
        return self.base_model.get_input_embeddings().weight.device

    def condition(self, input_ids, source, direction, variant="full"):
        if variant not in VARIANTS:
            raise ValueError(variant)
        if direction.shape != input_ids.shape[:1] or not direction.ge(0).logical_and(
            direction.le(1)
        ).all():
            raise ValueError("One translation direction (0 or 1) per prompt required")
        lengths = source.sum(1)
        positions = torch.arange(input_ids.size(1), device=input_ids.device)
        if (lengths == 0).any() or not torch.equal(source, positions < lengths[:, None]):
            raise ValueError("Expected contiguous nonempty source prefixes")
        embeddings = self.base_model.get_input_embeddings()(input_ids)
        if variant == "adapter_off":
            return embeddings, None
        width = int(lengths.max())
        mask = source[:, :width]
        head = embeddings[:, :width]
        x = head.float().masked_fill(~mask.unsqueeze(-1), 0)
        if variant != "no_direction":
            x = x + self.direction_embeddings(direction)[:, None, :]
        if variant != "no_encoder":
            x = self.proof_encoder(x, mask)
        logits = None
        if variant != "no_router":
            x, logits = self.complexity_router(x, mask)
        # Use the embedding scale of each source token. Restore original answer
        # and padding embeddings even when a shorter prompt shares this batch.
        scale = head.float().square().mean(-1, keepdim=True).sqrt()
        delta = (x * scale).masked_fill(~mask.unsqueeze(-1), 0)
        fused = head + delta.to(head.dtype)
        return torch.cat([fused, embeddings[:, width:]], dim=1), logits

    def forward(
        self, input_ids, attention_mask, labels, direction, complexity=None, variant="full"
    ):
        active = attention_mask.bool()
        target = labels.ne(-100)
        if (target & ~active).any() or not target.any(1).all():
            raise ValueError("Each row needs supervised answer tokens and masked padding")
        if (active[:, 1:] & ~active[:, :-1]).any():
            raise ValueError("Use right padding for training")
        fused, levels = self.condition(input_ids, active & ~target, direction, variant)
        outputs = self.base_model(
            inputs_embeds=fused, attention_mask=attention_mask, labels=labels,
            use_cache=False, return_dict=True,
        )
        loss = outputs.loss
        if levels is not None and complexity is not None and self.complexity_weight:
            loss = loss + self.complexity_weight * F.cross_entropy(levels, complexity)
        if not torch.isfinite(loss):
            raise FloatingPointError("Non-finite FIRMA loss")
        return {
            "loss": loss, "translation_loss": outputs.loss,
            "logits": outputs.logits, "complexity_logits": levels,
        }

    @torch.inference_mode()
    def generate(self, input_ids, direction, max_new_tokens, eos_id, pad_id, variant="full"):
        self.eval()
        if input_ids.ndim != 2 or input_ids.size(0) != 1:
            raise ValueError("Decode one unpadded prompt at a time")
        fused, _ = self.condition(input_ids, torch.ones_like(input_ids).bool(), direction, variant)
        return continuation(self.base_model, input_ids, max_new_tokens, eos_id, pad_id, fused)


def continuation(base, ids, budget, eos_id, pad_id, embeds=None):
    """One greedy decoder for FIRMA and unmodified causal baselines."""
    from transformers import GenerationConfig

    width = ids.size(1)
    if width == 0 or budget < 1 or width + budget > base.config.max_position_embeddings:
        raise ValueError("Empty prompt or invalid generation budget for model context")
    policy = GenerationConfig(
        do_sample=False, num_beams=1, max_new_tokens=budget,
        eos_token_id=eos_id, pad_token_id=pad_id, use_cache=True,
    )
    kwargs = {} if embeds is None else {"inputs_embeds": embeds}
    result = base.generate(
        input_ids=ids, attention_mask=torch.ones_like(ids),
        generation_config=policy, **kwargs,
    )
    if result.ndim != 2 or result.size(0) != 1 or not torch.equal(result[:, :width], ids):
        raise RuntimeError("Causal decoder returned an unexpected prompt prefix")
    if result.size(1) <= width or result.size(1) > width + budget:
        raise RuntimeError("Invalid continuation length")
    return result[0, width:]
