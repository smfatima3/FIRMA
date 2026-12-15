# Corrected Lean implementation

See [the repair report](REPAIRS.md) for the current model, full-split integration test and checks against the archived failures. Earlier release records follow.

## Historical source recovery

The [archive checks](LEGACY.md) cover the recovered submission, deleted files and selected original model, data and evaluation paths. The observed implementation failures are documented separately from the validation results for the maintained code below.

## Verification update

All 111 unproved propositions passed a separate Lean type check. The current proof release passed eight standard-library proof checks and twelve release tests including the historical score replay, split validation, dataset checksums and the offline explorer checks at 375 and 1,360 pixels in Chrome. The historical replay inputs match their original SHA-256 hashes after decompression. See the [proof report](PROOFS.md) and [Lean verification record](lean.json). The following earlier results refer to the previous release.

# Local validation record

Tested on Windows with Python 3.13.3 and CPU-only PyTorch 2.13.0. The model stack used Transformers 4.52.4, PEFT 0.15.2 and Accelerate 1.7.0. The data and metric checks used PyArrow 20.0.0, SacreBLEU 2.5.1, rouge-score 0.1.2 and NLTK 3.9.1.

| Check | Outcome |
|---|---|
| `python -m unittest discover -s tests -v` | 17 tests passed, including five offline model tests |
| Isolated environment | 12 data, page and metric tests passed. `pip check` found no inconsistent dependencies |
| Split rebuild | New output directory produced the same manifest and SHA-256 values |
| Legacy recovery | Local originals and public map both produced 182 training, 243 validation, 244 test pairs |
| Metric replay | All 2,400 saved per-direction metric values agreed within 6 × 10⁻¹⁶ |
| Training and generation | One pair per split, both directions, batch size 1, one epoch, local small Qwen2-family base. Saved and reloaded adapters and generated two nonempty, 12-token continuations |
| Static project page | Chrome at 320, 390, 768 and 1,440 pixels. All 195 examples in both directions displayed without horizontal overflow. The JSONL download matched the source bytes |
| Code quality | Ruff lint and formatting checks passed |

The short training run exercised the pipeline. Both continuations were incomplete, as expected under a 12-token cap. It provides no quality estimate. The offline model tests separately cover masking, nonzero gradients, a real LoRA checkpoint round trip, active ablation paths, and error propagation.

A second installation attempt could not reach PyPI. The isolated release tests used the declared dependencies from local distributions and the package cache. A fresh online installation, hosted CI, CUDA/4-bit execution, training at paper scale, live baseline inference, Lean elaboration and semantic equivalence checks remain unverified. No weights are included. Read the [audit](AUDIT.md) before interpreting the reported results.
