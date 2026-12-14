# Historical FIRMA code and data

This directory preserves the 2025 blind submission and files removed before its final commit. The current training and scoring tools live at the [repository root](../README.md). The two implementations have different assumptions. Run the current commands from the root.

| Location | Contents |
|---|---|
| [Submission](submission/) | The 28 files in the final submission tree, including the notebook with its stored outputs, figures, scripts, raw splits, original README and license |
| [Recovered files](recovered/) | The last visible version of each of 17 deleted paths, including six folder markers |
| [Original history](https://github.com/smfatima3/FIRMA/commits/codex/anonymous-history/) | 53 commits with their original IDs, parents, messages, authors and signatures |
| [Manifest](manifest.json) | Source commits, Git blob IDs, file modes, sizes and SHA-256 digests for each path |
| [Test report](../results/LEGACY.md) | Checks, reproduced defects, scope and limitations |

## What to look at

- [Lean model](submission/firma_model_lean.py) and [trainer](submission/train_firma_lean.py) define the original encoder, router, training loss, data preparation and generation path.
- [Lean evaluation](submission/evaluate_firma_lean.py), [baseline comparison](submission/baseline_comparison_script.py) and [Herald evaluation](submission/firma_herald_evaluation.py) describe separate experiments.
- [Phase 1 notebook](submission/Phase1_scripts/Phase_1.ipynb) and [saved baseline results](recovered/phase1_results/baseline_output_complete/evaluation_results/) preserve early exploratory work. The baseline files belong to a different experiment from the paper’s main comparison.
- [Mini model](recovered/mini/firma_mini.py) and [Phase 2 notebook script](recovered/phase2-firma-notebook.py) were recovered from earlier commits.
- [Historical dataset](submission/math_alignment_dataset/) retains all 702 training, 244 validation and 244 test rows. The second copy under `recovered/mini` is identical. See the [data card](../data/README.md) before using these rows.

## Provenance and use

The source was `anonymous-gihub99/FIRMA` at [dc08de3](https://github.com/smfatima3/FIRMA/commit/dc08de39345267ecae8b9ec5e732044f52782f05). The official history branch preserves the original tree. Paths in `recovered` come from the most recent commit containing each deleted path. Earlier revisions and replaced files are available by commit ID. The two roots keep the original capitalizations separate on case-insensitive filesystems.

Files in `submission` and `recovered` are historical evidence. Their instructions, references to external resources, proof placeholders, data issues and failure handling have been preserved. Avoid running historical installers or CLI entry points without reviewing them. Some attempt downloads, allow model-supplied code, use external APIs or substitute synthetic data. No trained weights were present in Git. The [original software license](submission/LICENSE) is retained. Dataset source terms apply separately.

## Repeat the checks

From the root of the official repository, the first command verifies the archived files and exercises the dependency-light checks. The second runs the CPU probes with PyTorch, NumPy and Transformers installed. Neither requires a downloaded checkpoint or an API key.

```bash
python -B legacy/checks.py
python -B legacy/checks.py --model
```

The tests deliberately reproduce some failures. A passing check for a documented defect means the original behavior is still observable. To reproduce the historical experiment itself, the original weights, precise data selection and run settings would still be needed.
