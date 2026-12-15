# Corrected Lean-Workbook implementation

[Run the code](../README.md#run-the-corrected-lean-model) · [Source](../firma_lean/) · [Regression tests](../tests/test_firma_lean.py) · [End-to-end test](../tests/test_lean_pipeline.py) · [Archived failures](LEGACY.md)

The 2025 submission and its recovered files remain byte-identical in [legacy](../legacy/README.md). The maintained edition in `firma_lean/` is derived from the Lean-Workbook variant of that submission. It has a new checkpoint format. No original trained FIRMA weights were available for these checks.

## What changed

| Submission behavior | Maintained path and regression check |
|---|---|
| Forward computed routed features but returned the bare decoder logits. Generation bypassed FIRMA. | [Model](../firma_lean/firma_model_lean.py) adds a scaled residual on source embeddings. Both paths call the same conditioning method. The translation loss alone updates the router, experts, direction embeddings, attention, feed-forward network and GRU. Disabling individual components changes the translation logits. |
| Bidirectional attention, recurrence or pooling could see answer tokens. | Attention keys, packed GRU lengths and pooling use only the known prompt. A target mutation and a different auxiliary label leave source logits and routing unchanged. Mixed-length and singleton predictions agree. |
| The trainer sampled separate pools. The evaluator loaded training data. | [Trainer](../firma_lean/train_firma_lean.py) verifies checksums and disjoint IDs, normalized formal statements and English text before applying a limit. The [evaluator](../firma_lean/evaluate_firma_lean.py) uses the same release and selects only test rows. With 1,000 fixture IDs, both 25-ID samples have zero overlap with 900 training IDs. |
| Padding received loss and truncation could remove every target. | [Batch construction](../firma/batches.py) tokenizes prompt and target separately, supervises the answer and EOS, masks padding by position and excludes both directions together when either is too long. An empty training set is an error. |
| Failure could yield synthetic data, zero loss, echoed prompts or blank predictions. | Loading and training errors propagate. Non-finite losses and gradients stop training. Decoding checks the exact token prefix and slices before decoding. Empty replies and handled generation failures are counted per ID and direction. |
| Several evaluators and incompatible comparison paths existed. | One evaluator handles FIRMA and causal baselines. [Comparison](../firma_lean/baseline_comparison_script.py) joins by ID, rejects mismatched protocols or references, and reports every requested direction alongside the subset answered by both systems. |
| Surface syntax or a constant validity label could suggest proof credit. | The trainer has no constant proof target. Predictions carry an unchecked status. Domain, logic and unfinished-proof flags only request review. Generated text is never executed. [Lean-checked references](PROOFS.md) are evaluated separately. |
| A partial adapter save could omit trained parameters. | [Checkpoint code](../firma_lean/checkpoint.py) stores all trainable tensors including LoRA in safetensors. Reload checks split hashes, revision, tokenizer fingerprint, weights digest, parameter names, shapes, dtypes and finite values. The tests compare logits and generated IDs after a fresh initialization. |
| Two notebook exports included IPython installs and top-level side effects. | [Phase 1 audit](../firma_lean/phase1.py) checks the recovered inputs, row map and three baseline reports without installation or API access. [Data recovery](../firma/legacy.py) is a separate command. These cover the surviving artifacts. The missing AI4M and Qwen notebook helper modules and external services were not reconstructed. |

## CPU verification

Run from the repository root with the model dependencies installed.

```bash
python -B legacy/checks.py --model
python -m unittest discover -s tests -p "test_firma_lean.py" -v
python -m unittest discover -s tests -p "test_lean_pipeline.py" -v
python -m unittest discover -s tests -p "test_release.py" -v
python -m unittest discover -s tests -p "test_proofs.py" -v
```

The archive harness intentionally reproduces historical failures. It rechecked 45 paths against the manifest and reproduced the disconnected router, split overlap, padding supervision and fallback outputs. The maintained tests use Python 3.13.3, PyTorch 2.13.0+cpu, Transformers 4.52.4, PEFT 0.15.2 and Accelerate 1.7.0. This verification used an in-memory filesystem for repository files and test outputs.

| Check | Result |
|---|---|
| Corrected Lean model, data, evaluation and checkpoint tests | 13 passed |
| Full pipeline on a random one-layer Qwen3 with LoRA | 1 passed |
| Release, metric replay, offline page and stored proof checks | 20 passed |
| Maintained command entry points | Training, evaluation, comparison and Phase 1 help loaded successfully |

The Qwen2 tests use a random one-layer decoder of width 32. In both directions, the first two greedy token IDs and logits agree with teacher forcing when given the same continuation. The checkpoint test trains for one step, reinitializes the adapters under a different seed and checks the restored outputs. Damaged and incomplete checkpoints are rejected.

The Qwen3 integration test supplies the same frozen random base and a 64-token fixture vocabulary to both systems. It trains on two released pairs in both directions, selects a checkpoint with two validation pairs, reloads it, then requests up to four new tokens for every test direction.

| System | Lean → English returned | English → Lean returned | Failed requests |
|---|---:|---:|---:|
| Corrected FIRMA fixture | 195 / 195 | 195 / 195 | 0 |
| Unmodified base fixture | 195 / 195 | 195 / 195 | 0 |

These counts measure whether the program produced nonempty output. Random weights, an artificial vocabulary and a four-token budget cannot estimate translation accuracy or the effect of FIRMA on a pretrained model.

## Scope

The loss combines causal translation cross-entropy with 0.1 times a four-way lexical complexity loss on the source. The encoder is the submission’s sequence model. There is no proof-tree parser, kernel loss, round-trip objective, proof-dependency graph or curriculum. The new training path uses a single device and ordinary LoRA. The smaller [root-level reconstruction](../README.md#train-and-evaluate-the-reconstruction) remains a separate experiment.

The checks did not download a pretrained model, run the original training schedule, call commercial APIs, test GPU execution or recompile Lean. A local base directory must be kept unchanged because its frozen weights are external. The historical scores and proof records are unchanged. New performance claims require trained weights, matching data and independent mathematical review.
