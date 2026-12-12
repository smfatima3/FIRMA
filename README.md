# FIRMA

**[Bidirectional Formal-Informal Mathematical Language Alignment with Proof-Theoretic Grounding](https://aclanthology.org/2025.mathnlp-main.5/)**

Maryam Fatima · MathNLP 2025 · Suzhou, China · pp. 62–76

[Paper](https://aclanthology.org/2025.mathnlp-main.5.pdf) · [Project page](https://smfatima3.github.io/FIRMA/) · [Dataset](data/README.md) · [Evaluation audit](results/AUDIT.md) · [Test record](results/VALIDATION.md) · [Citation](#citation)

FIRMA studies translation between Lean theorem statements and mathematical English. This repository contains archived model outputs, a script that reproduces the scores from those outputs, a new data split, and a trainable reconstruction. The original trained checkpoint is unavailable. The reconstruction has its own configuration and evaluation path.

## See a translation

Visit the [interactive translation explorer](https://smfatima3.github.io/FIRMA/#explore) or open [docs/index.html](docs/index.html) after downloading the repository. The page works offline. Explore all 195 distinct test problems, switch direction, and compare the saved answers with references. The first five examples include commentary.

In comparison row 28, FIRMA translated this statement into English.

```lean
theorem lean_workbook_plus_8738 (y₁ y₂ : ℝ)
    (h₁ : y₁ ^ 3 + y₁ = y₂ ^ 3 + y₂) : y₁ = y₂ := by sorry
```

> If $y_1^3 + y_1 = y_2^3 + y_2$, then $y_1 = y_2$

In the other direction, the model chose complex numbers. That small change makes the claim false because 0 and i both map to 0 under $x^3+x$. Text overlap alone cannot detect this error. The `sorry` placeholder also means there is no completed proof.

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

Each UTF-8 JSON line has `id`, `formal`, `informal` and `source_row`. Training and validation exclude all 258 distinct IDs found across the archived runs. The [data card](data/README.md) documents the filtering, two flagged test references and the separate recovery procedure for the early ProofNet/miniF2F experiments.

## Replay the published comparison

Create a virtual environment with `python -m venv .venv`. Activate it with `.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` on macOS or Linux.

```bash
python -m pip install -r requirements.txt
python -m firma.score
python -m unittest discover -s tests -p "test_release.py" -v
```

The scorer uses the bundled [200-row archive](data/comparison.jsonl). No model download, GPU, API credentials or Lean installation is needed. The values below are overall text-overlap scores on a 0–1 scale.

| System | Table 3, stored text | Prompt removed, same rows | First occurrence per problem |
|---|---:|---:|---:|
| FIRMA | 0.304 | 0.476 | 0.480 |
| BFS-Prover-V1-7B | 0.081 | 0.081 | 0.080 |
| REAL-Prover | 0.005 | 0.005 | 0.005 |

**Interpretation matters.** The paper column includes prompts in FIRMA’s saved predictions. The other columns are diagnostic rescores of existing text. One FIRMA continuation could not be isolated. REAL-Prover returned 374 empty strings in 400 directions. These runs cannot establish a fair comparative advantage or prove mathematical correctness. See the [full analysis](results/AUDIT.md) and [machine-readable results](results/rescore.json).

## Train and evaluate the reconstruction

The training path pairs a Qwen causal language model with LoRA, a direction embedding, causal attention on the source, a learned four-expert router and an auxiliary complexity loss. Prompts and padding are excluded from the translation loss. A pair that exceeds the token budget is logged and omitted in both directions. Missing data, failed generation and non-finite losses stop the run.

```bash
python -m pip install -r requirements-model.txt
python -m unittest discover -s tests -v
```

The [GitHub Actions template](ci/tests.yml) runs both test suites when installed under `.github/workflows/`. It is inactive in this release.

The model tests create a tiny random Qwen2 locally. To try a short training run on a pretrained Qwen base, use the following commands. The first run downloads [Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B) unless a local base directory is supplied. Allow several GB of memory. These commands test the pipeline and produce no meaningful benchmark estimate.

```bash
python train_firma.py --base Qwen/Qwen3-0.6B --limit 2 --batch-size 1 --out runs/smoke
python evaluate_firma.py --checkpoint runs/smoke --limit 2 --max-new-tokens 32 --out runs/smoke-eval
python -m firma.score --references runs/smoke-eval/references.jsonl --predictions runs/smoke-eval/predictions.jsonl
```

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

The software uses the [MIT license](LICENSE). Lean-Workbook material follows its [Apache 2.0 license](data/LICENSE-Apache-2.0.txt). See the [data card](data/README.md) for source revisions, changes and attribution. [Manrope](docs/fonts/Manrope-LICENSE.txt) and [DM Serif Display](docs/fonts/DMSerifDisplay-LICENSE.txt) are bundled under the SIL Open Font License. Model weights are obtained separately under their upstream terms.
