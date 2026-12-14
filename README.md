# FIRMA

**[Bidirectional Formal-Informal Mathematical Language Alignment with Proof-Theoretic Grounding](https://aclanthology.org/2025.mathnlp-main.5/)**

Maryam Fatima · MathNLP 2025 · Suzhou, China · pp. 62–76

[Paper](https://aclanthology.org/2025.mathnlp-main.5.pdf) · [Project page](https://smfatima3.github.io/FIRMA/) · [Dataset](data/README.md) · [Original code](#original-code-and-recovered-experiments) · [Evaluation audit](results/AUDIT.md) · [Test record](results/VALIDATION.md) · [Citation](#citation)

FIRMA studies translation between Lean theorem statements and mathematical English. This repository contains the [original submission and recovered files](legacy/README.md), a [replay of the published scores](#replay-the-published-comparison), [Lean-checked reference proofs](results/PROOFS.md) and a [trainable reconstruction](#train-and-evaluate-the-reconstruction). The original trained checkpoint is unavailable.

## A theorem with a checked proof

[Open row 28](https://smfatima3.github.io/FIRMA/#row-28) · [Lean source](docs/Firma.lean) · [83 proved pairs](data/proved.jsonl) · [Verification report](results/PROOFS.md)

> For real numbers y₁ and y₂, if y₁³ + y₁ = y₂³ + y₂, then y₁ = y₂.

```lean
import Mathlib

theorem lean_workbook_plus_8738 (y₁ y₂ : ℝ)
    (h₁ : y₁ ^ 3 + y₁ = y₂ ^ 3 + y₂) : y₁ = y₂ := by
  have hp : 0 < y₁ ^ 2 + y₁ * y₂ + y₂ ^ 2 + 1 := by
    nlinarith [sq_nonneg (y₁ + y₂), sq_nonneg y₁, sq_nonneg y₂]
  have hz : (y₁ - y₂) * (y₁ ^ 2 + y₁ * y₂ + y₂ ^ 2 + 1) = 0 := by
    linear_combination h₁
  exact sub_eq_zero.mp ((mul_eq_zero.mp hz).resolve_right hp.ne')
```

Subtract the two sides and factor out $y_1-y_2$. The remaining factor is $1+((y_1+y_2)^2+y_1^2+y_2^2)/2$, which is strictly positive over the reals. The first factor must therefore be zero.

The archived English left the domain implicit. In the reverse direction FIRMA chose ℂ. Since $i^3+i=0^3+0=0$ and $i\ne 0$, the complex claim is false. [The Lean file](docs/Firma.lean) proves both the real theorem and the failure of injectivity over ℂ.

## What Lean checked

The [explorer](https://smfatima3.github.io/FIRMA/#explore) covers all 195 comparison problems. It works offline from [docs/index.html](docs/index.html). Switch direction, filter by proof status and open the saved answer to compare it with the reference.

| Outcome | Problems |
|---|---:|
| Original statement proved | 71 |
| Proved after updating notation or qualifying a name | 7 |
| Revised mathematical statement proved | 5 |
| Real interpretation refuted by a counterexample | 1 |
| Still unproved | 111 |

The 111 open propositions [passed a separate type check](docs/Statements.lean). Establishing their truth and reviewing their English translations remain open tasks.

The 83 proofs and two counterexamples were written and checked after publication. One counterexample shares row 28 with a proof. These counts describe the reference collection. They do not measure FIRMA’s accuracy. Use [proved.jsonl](data/proved.jsonl) for complete proofs and [verification.jsonl](data/verification.jsonl) for per-problem decisions. Training, validation and test pairs contain statements without proof bodies.

```bash
python -m firma.proofs
python -m unittest discover -s tests -p "test_proofs.py" -v
```

These commands check the stored verification record and dataset integrity using the standard library. To independently recheck the proofs with Lean and Mathlib, install [Elan](https://github.com/leanprover/elan) and run the following from the repository root.

```bash
lake update
lake exe cache get
python -m firma.proofs --lean
lake env lean docs/Statements.lean
```

## Start with the data

Use Python 3.11–3.13 and run the commands from the repository root. The first command needs only the standard library.

```bash
python -m firma.data
```

| Split | Pairs | Purpose |
|---|---:|---|
| [Training](data/train.jsonl) | 9,511 | New, filtered Lean-Workbook pairs |
| [Validation](data/valid.jsonl) | 256 | Model selection |
| [Test](data/test.jsonl) | 195 | One reference per distinct problem in the original comparison |

Each UTF-8 JSON line has `id`, `formal`, `informal` and `source_row`. Training and validation exclude all 258 distinct IDs found across the archived runs. The [data card](data/README.md) documents the filtering, the reviewed test references and the separate recovery procedure for the early ProofNet/miniF2F experiments.

## Replay the published comparison

Create a virtual environment with `python -m venv .venv`. Activate it with `.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` on macOS or Linux.

```bash
python -m pip install -r requirements.txt
python -m firma.score
python -m unittest discover -s tests -p "test_release.py" -v
```

The scorer uses the bundled [200-row archive](data/history/comparison.jsonl.gz). No model download, GPU, API credentials or Lean installation is needed. The values below are overall text-overlap scores on a 0–1 scale.

| System | Table 3, stored text | Prompt removed, same rows | First occurrence per problem |
|---|---:|---:|---:|
| FIRMA | 0.304 | 0.476 | 0.480 |
| BFS-Prover-V1-7B | 0.081 | 0.081 | 0.080 |
| REAL-Prover | 0.005 | 0.005 | 0.005 |

**Interpretation matters.** The paper column includes prompts in FIRMA’s saved predictions. The other columns are diagnostic rescores of existing text. One FIRMA continuation could not be isolated. REAL-Prover returned 374 empty strings in 400 directions. These runs cannot establish a fair comparative advantage or prove mathematical correctness. See the [full analysis](results/AUDIT.md) and [machine-readable results](results/rescore.json).

## Original code and recovered experiments

[2025 submission](legacy/submission/) · [Recovered files](legacy/recovered/) · [Original 53 commits](https://github.com/smfatima3/FIRMA/commits/codex/anonymous-history/) · [Test findings](results/LEGACY.md)

The original [Lean model](legacy/submission/firma_model_lean.py) and [training script](legacy/submission/train_firma_lean.py) are available alongside the [Phase 1 notebook](legacy/submission/Phase1_scripts/Phase_1.ipynb), [historical data](legacy/submission/math_alignment_dataset/) and [baseline reports](legacy/recovered/phase1_results/baseline_output_complete/evaluation_results/). The [archive guide](legacy/README.md) identifies all 28 final files and 17 recovered paths.

**Use the historical code with care.** In a CPU test with a small random Qwen2, the original Lean wrapper returned the base model’s translation logits, and its router received no gradients. The original split logic also produced overlapping training and evaluation IDs on synthetic data. These checks expose failure modes. They do not establish how often they occurred in the published experiments.

Run `python -B legacy/checks.py` to check the archive and `python -B legacy/checks.py --model` for the CPU probes. The original trained checkpoint remains unavailable. The training instructions below use the separately maintained reconstruction.

## Train and evaluate the reconstruction

The training path pairs a Qwen causal language model with LoRA, a direction embedding, causal attention on the source, a learned four-expert router and an auxiliary complexity loss. Prompts and padding are excluded from the translation loss. A pair that exceeds the token budget is logged and omitted in both directions. Missing data, failed generation and non-finite losses stop the run.

```bash
python -m pip install -r requirements-model.txt
python -m unittest discover -s tests -v
```

The [GitHub Actions template](ci/tests.yml) runs the test suites when installed under `.github/workflows/`. It is inactive in this release.

The model tests create a tiny random Qwen2 locally. To try a short training run on a pretrained Qwen base, use the following commands. The first run downloads [Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B) unless a local base directory is supplied. Allow several GB of memory. These commands test the pipeline and produce no meaningful benchmark estimate.

```bash
python train_firma.py --base Qwen/Qwen3-0.6B --limit 2 --batch-size 1 --out runs/smoke
python evaluate_firma.py --checkpoint runs/smoke --limit 2 --max-new-tokens 32 --out runs/smoke-eval
python -m firma.score --references runs/smoke-eval/references.jsonl --predictions runs/smoke-eval/predictions.jsonl
```

New scores include per-ID review flags for missing bodies, unfinished proofs, trailing text and mismatches in domain or logical symbols. These checks never execute predictions. See the [diagnostics](results/PROOFS.md#translation-diagnostics).

For a new experiment omit `--limit`, choose fresh output directories, and set `--epochs` and `--device` explicitly. CPU is the default. The optional `--device cuda --four-bit` path requires a compatible bitsandbytes installation and has not been tested here. Save the base model version with the experiment. Checkpoints contain adapter weights, tokenizer, configuration, split hashes and loss history. They require the same base weights on reload.

For a controlled inference comparison, repeat evaluation on the same checkpoint and rows with `--variant no_attention`, `no_router`, `no_direction` or `adapter_off`. The last option disables the source adapter while keeping LoRA. These are inference interventions. They cannot establish how separately retrained models would perform.

The reconstruction uses lexical complexity labels and causal masking. It omits the paper’s tree encoder, proof-dependency mask, round-trip and verifier losses, and progressive training. See [implementation scope](results/AUDIT.md#implementation-scope).

## Project page

To refresh the offline archive after an approved data change, run `python -m firma.site`. Preview locally with `python -m http.server 8000 --directory docs --bind 127.0.0.1` and open [the local page](http://127.0.0.1:8000/). The folder is self-contained and can be served from [GitHub Pages using the branch’s /docs folder](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

## Citation

```bibtex
@inproceedings{fatima-2025-firma,
  title = "{FIRMA}: Bidirectional Formal-Informal Mathematical Language Alignment with Proof-Theoretic Grounding",
  author = "Fatima, Maryam",
  booktitle = "Proceedings of The 3rd Workshop on Mathematical Natural Language Processing ({M}ath{NLP} 2025)",
  month = nov,
  year = "2025",
  address = "Suzhou, China",
  publisher = "Association for Computational Linguistics",
  pages = "62--76",
  doi = "10.18653/v1/2025.mathnlp-main.5",
  url = "https://aclanthology.org/2025.mathnlp-main.5/"
}
```

## Licenses and attribution

The software uses the [MIT license](LICENSE). The [archived code](legacy/submission/LICENSE) retains its original notice. Lean-Workbook material follows its [Apache 2.0 license](data/LICENSE-Apache-2.0.txt). See the [data card](data/README.md) for source revisions, changes and attribution. [Manrope](docs/fonts/Manrope-LICENSE.txt) and [DM Serif Display](docs/fonts/DMSerifDisplay-LICENSE.txt) are bundled under the SIL Open Font License. Model weights are obtained separately under their upstream terms.
