# Checks on the 2025 FIRMA submission

[Browse the preserved files](../legacy/README.md) · [Original commit](https://github.com/smfatima3/FIRMA/commit/dc08de39345267ecae8b9ec5e732044f52782f05) · [Run the checks](../legacy/checks.py)

**For new runs use the [corrected Lean implementation](../README.md#run-the-corrected-lean-model).** The [repair report](REPAIRS.md) maps these observations to regression tests. The checks on this page intentionally reproduce the archived behavior.

The recovered code explains several ways that training and evaluation could go wrong. **The original Lean wrapper returned the base model’s translation logits on our test input.** The router received no gradient from the combined loss. Separately, independently sampled splits overlapped on controlled inputs. These are reproducible behaviors of the archived code. They do not establish which exact version or configuration produced a particular paper result.

## Tests and observations

We tested selected original Python class definitions on CPU with Python 3.13.3, PyTorch 2.13.0+cpu, NumPy 2.3.0 and Transformers 4.52.4. The [test harness](../legacy/checks.py) loads these definitions directly from the archived source while skipping top-level imports, installers and entry points. It supplies deterministic records and a character tokenizer in place of remote data and pretrained tokenization.

### Translation path

The [model](../legacy/submission/firma_model_lean.py#L392-L485) ran against a randomly initialized one-layer Qwen2 with hidden size 32. The probe overrides the base model loader and disables quantization, LoRA and gradient checkpointing. No pretrained weights were downloaded.

| Probe | Observed behavior |
|---|---|
| Exercise the proof encoder, router and bidirectional dataset tensors | Both modules returned finite values. The original model computed a finite loss on the dataset tensors. |
| Backpropagate the combined loss | The proof encoder received gradients. Every parameter in the complexity router had a missing gradient. |
| Compare the translation logits | They matched the base model exactly. Changing the direction embeddings and zeroing the router left them unchanged. |
| Compare greedy generation | The output matched the base model. A forced generation exception returned the input prompt unchanged. |

The original forward method computes routed features but does not use them to produce the returned logits. The generate method calls the base model directly. Auxiliary losses can still influence trainable base parameters during training. These checks cannot measure the effects of those losses on a trained model.

### Data and evaluation

| Probe | Observed behavior |
|---|---|
| [Training splits](../legacy/submission/train_firma_lean.py#L353-L381) with 1,000 synthetic IDs | The trainer selected 900 training, 25 validation and 25 test IDs. All 25 validation and all 25 test IDs also appeared in training. Different sample caps let each split start from a different pool. |
| [Evaluation loader](../legacy/submission/evaluate_firma_lean.py#L293-L317) with 100 synthetic IDs | All 90 training IDs appeared in the 100 evaluation IDs. These are fixture counts. The actual historical overlap remains unknown. |
| [Training labels](../legacy/submission/train_firma_lean.py#L251-L302) | The prompt was masked, but right-padding tokens remained supervised. A 12-token budget left one example with no supervised translation target. |
| Force a training data loading error | The dataset returned ten synthetic examples. |
| [Comparison decoder](../legacy/submission/baseline_comparison_script.py#L319-L355) | A whitespace change kept the input in the decoded answer. A forced exception became an empty string. |
| [Lean checks](../legacy/submission/evaluate_firma_lean.py#L156-L239) | Both tested validators returned an unknown verdict without Lean. The surface check accepted a false claim with an invalid proof. No proof credit is assigned for passing that check. |

The historical baseline comparison needs fresh runs with fixed, shared evaluation IDs, continuation-only decoding and explicit failure counts. See the [evaluation audit](AUDIT.md) for the separate analysis of the saved paper outputs.

### Archive integrity and syntax

- All 45 archived paths have a source commit, Git blob ID, mode, size and SHA-256 digest in the [manifest](../legacy/manifest.json). The submission tree is identical to the original Git tree. The history branch preserves the 53 original commits, 73 trees and 55 blobs.
- The 702 training, 244 validation and 244 test rows parsed with their historical field names. All three Mini copies matched byte for byte. These checks do not assess mathematical equivalence.
- All six recovered Phase 1 JSON files parsed. The three individual baseline metric objects matched the corresponding entries in [all_results.json](../legacy/recovered/phase1_results/baseline_output_complete/evaluation_results/all_results.json).
- Sixteen of 18 Python files compiled unchanged. The two [Phase 1 notebook exports](../legacy/submission/Phase1_scripts/) use IPython shell syntax on line 5. They compiled after the harness omitted their shell installation lines in memory. All 11 notebook code cells compiled under the same rule. The notebook cells were not run.
- The helper checks exercised all four complexity levels in the original, T4 and Mini implementations and checked theorem-name extraction and bracket nesting. [evaluate.py](../legacy/submission/evaluate.py) contains three definitions each of `FIRMAEvaluator` and `main`.

## Reproduction limits

Run `python -B legacy/checks.py --model` from the repository root to repeat these checks. A successful run confirms the expected observations, including the documented failures. The script does not perform a training run, access commercial APIs, execute generated Lean code, or validate the 2025 model’s performance. No original trained checkpoint was found in the transferred Git history. The [verified reference proofs](PROOFS.md) and the [current reconstruction](../README.md#train-and-evaluate-the-reconstruction) are separate post-publication work.
