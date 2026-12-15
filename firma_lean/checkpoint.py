"""Versioned FIRMA + LoRA checkpoints, without duplicating frozen Qwen weights."""

import hashlib
import json

import torch
from peft import LoraConfig, get_peft_model
from safetensors.torch import load, save
from transformers import AutoModelForCausalLM, AutoTokenizer

from .firma_model_lean import FIRMA

FORMAT = "firma-lean-v1"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load_base(name, revision, device):
    base = AutoModelForCausalLM.from_pretrained(
        name, revision=revision, use_safetensors=True, trust_remote_code=False
    )
    resolved = getattr(base.config, "_commit_hash", None) or revision
    tok = AutoTokenizer.from_pretrained(
        name, revision=resolved, use_fast=True, trust_remote_code=False
    )
    if tok.eos_token_id is None or not tok.is_fast:
        raise ValueError("A fast tokenizer with an EOS token is required")
    if tok.pad_token_id is None:
        tok.pad_token = tok.eos_token
    return base.to(device), tok, resolved


def wrap(base, rank):
    if rank < 1:
        raise ValueError("LoRA rank must be positive")
    config = LoraConfig(
        task_type="CAUSAL_LM", r=rank, lora_alpha=2 * rank, lora_dropout=0.1,
        target_modules=[
            "q_proj", "k_proj", "v_proj", "o_proj",
            "gate_proj", "up_proj", "down_proj",
        ],
    )
    device = base.get_input_embeddings().weight.device
    return FIRMA(get_peft_model(base, config)).to(device)


def trainable(model):
    return {k: p for k, p in model.named_parameters() if p.requires_grad}


def serialize(model):
    state = {k: p.detach().cpu().contiguous() for k, p in trainable(model).items()}
    if not any("lora_" in k for k in state):
        raise ValueError("Missing trainable LoRA adapter")
    return save(state)


@torch.no_grad()
def restore(model, buffer):
    params = trainable(model)
    stored = load(buffer)
    if params.keys() != stored.keys():
        raise ValueError("Checkpoint parameter names do not match FIRMA + LoRA")
    for key, p in params.items():
        w = stored[key]
        if p.shape != w.shape or p.dtype != w.dtype or not torch.isfinite(w).all():
            raise ValueError(f"Incompatible weights for {key}")
    for key, p in params.items():
        p.copy_(stored[key])
    return model.eval()


def fingerprint(tok):
    return digest(json.dumps(
        [json.loads(tok.backend_tokenizer.to_str()), tok.eos_token_id, tok.pad_token_id],
        sort_keys=True,
    ).encode())


def write_checkpoint(path, model, metadata):
    weights = serialize(model)
    metadata["weights_sha256"] = digest(weights)
    (path / "weights.safetensors").write_bytes(weights)
    (path / "run.json").write_text(
        json.dumps(metadata, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def reload_model(path, split_hashes, device):
    meta = json.loads((path / "run.json").read_text(encoding="utf-8"))
    if meta["format"] != FORMAT or meta["splits"] != split_hashes:
        raise ValueError("Incompatible checkpoint format or changed split files")
    weights = (path / "weights.safetensors").read_bytes()
    if digest(weights) != meta["weights_sha256"]:
        raise ValueError("Checkpoint checksum mismatch")
    base, tok, revision = load_base(meta["base"], meta["revision"], device)
    if revision != meta["revision"] or fingerprint(tok) != meta["tokenizer_sha256"]:
        raise ValueError("Base revision or tokenizer changed")
    return restore(wrap(base, meta["rank"]), weights), tok, meta
