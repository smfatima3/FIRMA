"""Offline checks for the archived FIRMA submission. Run from the repository root.

The script checks pinned files before loading any original definitions. It never
runs the archival installers, command-line entry points or network loaders.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import logging
import re
import sys
import warnings
from dataclasses import dataclass, field
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Dict, List, Optional, Tuple

PIN = "dc08de39345267ecae8b9ec5e732044f52782f05"


def check(ok, what):
    if not ok:
        raise AssertionError(what)
    print("OK", what)


def inventory(archive, read):
    check(archive["source_head"] == PIN and len(set(archive["commits"])) == 53,
          "source head and 53 unique commits")
    records = archive["paths"]
    check(len(records) == len({v["path"] for v in records}) == 45,
          "45 distinct paths")
    files = {}
    for v in records:
        data = read(v["path"])
        git_id = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data)
        if (v["size"] != len(data) or v["blob"] != git_id.hexdigest()
                or v["sha256"] != hashlib.sha256(data).hexdigest()
                or v["source_commit"] not in archive["commits"]):
            raise ValueError("Archive mismatch in " + v["path"])
        files[v["path"]] = data
    check(sum(n.startswith("submission/") for n in files) == 28,
          "28 original plus 17 recovered files match the manifest")
    return files


def syntax(files):
    def clean(s):
        return "\n".join("" if t.lstrip().startswith("!pip ") else t
                         for t in s.splitlines())

    nb = json.loads(files["submission/Phase1_scripts/Phase_1.ipynb"])
    cells = [v for v in nb["cells"] if v["cell_type"] == "code"]
    for i, cell in enumerate(cells):
        compile(clean("".join(cell["source"])), f"cell {i}", "exec")
    check(len(cells) == 11, "11 notebook cells compile after omitting shell installs")
    raw, specials = [], []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for name, data in sorted(files.items()):
            if not name.endswith(".py"):
                continue
            try:
                compile(data, name, "exec")
                raw.append(name)
            except SyntaxError as exc:
                print("SCRIPT SYNTAX", name, exc.lineno, exc.msg)
                compile(clean(data.decode("utf-8-sig")), name, "exec")
                specials.append(name)
    print("Plain Python files compiled", len(raw), "notebook exports", len(specials))
    check({Path(n).name for n in specials} == {
        "phase1-ai4m-notebook.py", "run-phase1-notebook.py"
    }, "only the two IPython exports need shell syntax removed")
    tree = ast.parse(files["submission/evaluate.py"])
    defs = [x.name for x in tree.body if isinstance(x, (ast.FunctionDef, ast.ClassDef))]
    check(defs.count("FIRMAEvaluator") == defs.count("main") == 3,
          "observed three definitions each of FIRMAEvaluator and main in evaluate.py")


def data_checks(files):
    for split, expected in [("train", 702), ("valid", 244), ("test", 244)]:
        name = "math_alignment_dataset/" + split + "_clean.json"
        raw = files["submission/" + name]
        rows = json.loads(raw)
        key = "informal_statement" if split == "train" else "informal_stmt"
        check(len(rows) == expected and all(key in x and "formal_statement" in x for x in rows),
              f"{split} schema and {expected} rows")
        check(files["recovered/mini/" + name] == raw, split + " mini copy is identical")
    prefix = "recovered/phase1_results/baseline_output_complete/evaluation_results/"
    metrics = {n[len(prefix):-5]: json.loads(v) for n, v in files.items()
               if n.startswith(prefix) and n.endswith(".json")}
    check(len(metrics) == 6, "six historical results files parse")
    all_results = metrics["all_results"]
    check(len(all_results) == 3 and
          all(metrics[name + "_results"] == row for name, row in all_results.items()),
          "individual Phase 1 baseline results agree with the aggregate")


def original(files, path, names, **extras):
    """Load only the named original class bodies and skip module-level side effects."""
    definitions = [d for d in ast.parse(files[path], filename=path).body
                   if isinstance(d, ast.ClassDef) and d.name in names]
    if {d.name for d in definitions} != set(names):
        raise ValueError("Missing class in " + path)
    namespace = dict(globals(), **extras)
    exec(compile(ast.Module(body=definitions, type_ignores=[]), path, "exec"), namespace)
    return SimpleNamespace(**{name: namespace[name] for name in names})


def helpers(files):
    for path in ("submission/firma_model.py", "submission/firma_model_t4.py",
                 "recovered/mini/firma_mini.py"):
        classifier = original(files, path, ["ComplexityAnalyzer"]).ComplexityAnalyzer()
        check([classifier.compute_complexity(x) for x in ("=", "∀", "∧", "∫")] == [1, 2, 3, 4],
              path + " complexity levels")
    curation = original(files, "submission/Phase1_scripts/updated_dataset_curation.py",
                        ["AI4MDatasetCurator"]).AI4MDatasetCurator
    obj = object.__new__(curation)
    check(obj.extract_theorem_name("theorem example_a : True") == "example_a"
          and obj._get_nesting_level("([x])") == 2, "Phase 1 curation helpers")
    validator = original(files, "submission/evaluate_firma_lean.py",
                         ["Lean4Validator"]).Lean4Validator
    v = object.__new__(validator)
    v.lean4_available = False
    check(v.validate_theorem("theorem t : True")[0] is None,
          "unavailable Lean returns an unknown verdict")
    check(not v.check_syntax("theorem t (x : Nat"), "unbalanced binder rejected")
    check(v.check_syntax("theorem t : False := by trivial"),
          "reproduced a false positive in the surface syntax screen")
    herald = original(files, "submission/firma_herald_evaluation.py",
                      ["Lean4Validator"]).Lean4Validator
    alt = object.__new__(herald)
    alt.lean4_available = False
    check(alt.validate_proof("theorem t : True", "by trivial")[0] is None,
          "Herald validator abstains without Lean")


def model_checks(files):
    import numpy as np
    import torch
    import transformers
    from torch import nn
    from transformers import Qwen2Config, Qwen2ForCausalLM

    torch.manual_seed(7)
    torch.set_num_threads(1)
    print("Python", sys.version.split()[0], "torch", torch.__version__,
          "numpy", np.__version__, "transformers", transformers.__version__)
    log = logging.getLogger("legacy")
    log.addHandler(logging.NullHandler())
    lib = dict(torch=torch, nn=nn, F=nn.functional, np=np, logger=log)

    def records(*args, **kwargs):
        return [dict(id=str(i), status="proved", formal_statement="theorem t : True",
                     natural_language_statement="True") for i in range(100)]

    class Tokenizer:
        """One token per character, with right padding and truncation."""
        def __call__(self, text, max_length, padding=None, **kw):
            ids = [3 + ord(ch) % 54 for ch in text][:max_length]
            if padding is None:
                return dict(input_ids=ids)
            t = torch.tensor([ids + [0] * (max_length - len(ids))])
            return dict(input_ids=t, attention_mask=(t != 0).long())

    train = original(files, "submission/train_firma_lean.py",
                     ["ComplexityAnalyzer", "LeanWorkbookDataset", "FIRMATrainer"],
                     Dataset=torch.utils.data.Dataset, load_dataset=records,
                     tqdm=lambda x, **kw: x, **lib)
    ds = train.LeanWorkbookDataset(Tokenizer(), max_length=128)
    check(len(ds) == 180 and ds[0]["direction"].item() == 0 and ds[1]["direction"].item() == 1,
          "90 training items in both directions")
    check(ds[0]["labels"][0].item() == -100,
          "first prompt token is excluded from the loss")
    pad = ds[0]["attention_mask"] == 0
    check(pad.any() and (ds[0]["labels"][pad] == 0).all(),
          "reproduced padding tokens counted as labels")
    short = train.LeanWorkbookDataset(Tokenizer(), max_length=12)
    check((short[0]["labels"] == -100).all(),
          "reproduced truncated pair with no supervised target")
    ds_module = train.LeanWorkbookDataset.__init__.__globals__

    def fail(*args, **kwargs):
        raise RuntimeError("deliberate offline failure")

    def thousand(*args, **kwargs):
        return [dict(id=str(i), status="proved", formal_statement="theorem t : True",
                     natural_language_statement="True") for i in range(1000)]

    ds_module["load_dataset"] = thousand
    trainer = object.__new__(train.FIRMATrainer)
    trainer.tokenizer = Tokenizer()
    trainer.training_config = SimpleNamespace(max_samples=1000)
    trainer.model_config = SimpleNamespace(max_length=128)
    trainer._setup_datasets()
    splits = [{d["id"] for d in dataset.data} for dataset in
              (trainer.train_dataset, trainer.val_dataset, trainer.test_dataset)]
    print("Synthetic split sizes", list(map(len, splits)),
          "train/validation overlap", len(splits[0] & splits[1]),
          "train/test overlap", len(splits[0] & splits[2]))
    check(bool(splits[0] & splits[1] and splits[0] & splits[2]),
          "original trainer can select overlapping splits with different caps")
    ds_module["load_dataset"] = fail
    dummy = train.LeanWorkbookDataset(Tokenizer())
    check(len(dummy.data) == 10 and dummy.data[0]["id"] == "dummy_0",
          "reproduced synthetic training fallback on loader failure")

    ev = original(files, "submission/evaluate_firma_lean.py", ["FIRMAEvaluator"],
                  load_dataset=records, **lib)
    evaluator = object.__new__(ev.FIRMAEvaluator)
    evaluator.config = SimpleNamespace(dataset_name="fixture", max_samples=100)
    evaluator.complexity_analyzer = train.ComplexityAnalyzer()
    evaluator._load_dataset()
    overlap = {d["id"] for d in ds.data} & {d["id"] for d in evaluator.test_data}
    check(len(overlap) == 90, "reproduced 90 overlapping IDs on a 100-item synthetic fixture")

    comparison = original(files, "submission/baseline_comparison_script.py",
                          ["BaselineComparator"], **lib)
    comparator = object.__new__(comparison.BaselineComparator)
    comparator.device = "cpu"
    comparator.config = SimpleNamespace(max_new_tokens=3, temperature=1, top_p=1,
                                        do_sample=False, num_beams=1)

    class DecodeProbe:
        pad_token_id, eos_token_id = 0, 2

        def __call__(self, *args, **kwargs):
            return {"input_ids": torch.tensor([[8, 9]])}

        def decode(self, *args, **kwargs):
            return "theorem t answer"

    echo = SimpleNamespace(generate=lambda **kw: torch.tensor([[8, 9, 10]]))
    leaked = comparator.generate_translation(echo, DecodeProbe(), "theorem  t")
    check(leaked == "theorem t answer", "prompt retained when whitespace changes")
    broken = SimpleNamespace(generate=fail)
    check(comparator.generate_translation(broken, DecodeProbe(), "t") == "",
          "baseline generation exception becomes a blank string")

    lean = original(files, "submission/firma_model_lean.py",
                    ["FIRMAConfig", "ProofStructureEncoder", "ComplexityRouter", "FIRMA"],
                    **lib)
    config = Qwen2Config(vocab_size=64, hidden_size=32, intermediate_size=48,
                         num_hidden_layers=1, num_attention_heads=4, num_key_value_heads=2,
                         max_position_embeddings=160, pad_token_id=0, eos_token_id=2)

    class Probe(lean.FIRMA):
        def _init_base_model(self):
            self.base_model = Qwen2ForCausalLM(config)

    cfg = lean.FIRMAConfig(hidden_dim=32, use_lora=False, use_4bit=False,
                           gradient_checkpointing=False, device="cpu", mixed_precision=False)
    model = Probe(cfg).eval()
    ids = torch.tensor([[3, 4, 5, 6, 7, 8], [9, 8, 7, 6, 0, 0]])
    mask = ids.ne(0).long()
    labels = ids.masked_fill(mask == 0, -100)
    fields = dict(input_ids=ids, attention_mask=mask, labels=labels,
                  complexity=torch.tensor([1, 3]), direction=torch.tensor([0, 1]),
                  formality=torch.tensor([0.2, 0.8]), proof_valid=torch.tensor([1, 1]))
    encoded = model.proof_encoder(model.base_model.get_input_embeddings()(ids), mask)
    routed, scores = model.complexity_router(encoded)
    check(encoded.shape == routed.shape == (2, 6, 32) and scores.shape == (2, 4)
          and torch.isfinite(routed).all(), "encoder and router produce finite tensors")
    actual = {k: torch.stack([ds[0][k], ds[1][k]]) for k in ds[0]}
    with torch.no_grad():
        check(torch.isfinite(model(**actual).loss), "trainer dataset tensors reach model loss")
    out = model(**fields)
    check(out.logits.shape == (2, 6, 64) and torch.isfinite(out.loss),
          "original forward returns finite combined loss")
    out.loss.backward()
    check(any(p.grad is not None and p.grad.abs().sum() > 0
              for p in model.proof_encoder.parameters()), "auxiliary loss reaches proof encoder")
    check(all(p.grad is None for p in model.complexity_router.parameters()),
          "reproduced missing gradient on every complexity router parameter")
    with torch.no_grad():
        ref = model.base_model(input_ids=ids, attention_mask=mask)
        check(torch.equal(ref.logits, out.logits), "wrapper and base return identical logits")
        model.direction_embeddings.weight.add_(100)
        for p in model.complexity_router.parameters():
            p.zero_()
        check(torch.equal(out.logits, model(**fields).logits),
              "perturbing direction embeddings and router leaves logits unchanged")
        g = dict(input_ids=ids[:1], attention_mask=mask[:1], max_new_tokens=3,
                 do_sample=False, pad_token_id=0)
        seq = model.generate(**g)
        check(seq.size(1) > ids.size(1) and torch.equal(seq, model.base_model.generate(**g)),
              "greedy output matches direct Qwen2 generation")
        model.base_model.generate = fail
        check(torch.equal(model.generate(**g), g["input_ids"]),
              "reproduced prompt returned unchanged on generation failure")


def run(archive, read, runtime=False):
    files = inventory(archive, read)
    syntax(files)
    data_checks(files)
    helpers(files)
    if runtime:
        model_checks(files)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", action="store_true", help="Run offline CPU model probes")
    root = Path(__file__).resolve().parent
    run(json.loads((root / "manifest.json").read_text(encoding="utf-8")),
        lambda name: (root / name).read_bytes(), parser.parse_args().model)
