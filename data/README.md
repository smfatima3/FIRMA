# FIRMA data card

These files support two different uses. The ordered archives let readers inspect the 2025 experiments. The split files provide a new starting point for training a translator without repeating known evaluation problems. The exact historical training split is unknown.

## Paired statements

| File | Rows | Selection |
|---|---:|---|
| [train.jsonl](train.jsonl) | 9,511 | Remaining eligible problems after validation selection |
| [valid.jsonl](valid.jsonl) | 256 | First eligible problems ordered by the SHA-256 of the ID |
| [test.jsonl](test.jsonl) | 195 | First occurrence of each distinct ID in the main comparison |

Each line is a UTF-8 JSON object. `id` is the upstream problem identifier. `formal` is a Lean theorem statement. `informal` is the original natural-language problem, often with LaTeX. `source_row` is the zero-based row index in the pinned Parquet file. Whitespace and LaTeX are preserved.

Each formal statement ends with `by sorry`. The data is suitable for studying statement translation. It does not contain checked proofs. Upstream `proved` refers to the source record. A statement can be syntactically invalid, omit assumptions, or formalize a different problem. Assessing semantic equivalence requires review beyond the automated checks here.

## Source and transformations

The source is [internlm/Lean-Workbook](https://huggingface.co/datasets/internlm/Lean-Workbook/tree/2e066e310b2c6d2c27616927ae131f82901c8f1c), file `wkbk_1009.parquet`. Credit goes to the authors of [Lean Workbook](https://arxiv.org/abs/2406.03847). The upstream dataset card lists [Apache 2.0](LICENSE-Apache-2.0.txt). Changes in this distribution include selecting rows, dropping tactics and metadata, renaming fields, partitioning and converting to JSONL. Original source IDs are preserved. Model-generated strings have separate provenance and are not ground truth.

The builder applies the following procedure.

1. Start with 25,214 upstream rows. Keep 18,985 marked `proved`. Repeated IDs must agree on their paired text after normalization. Keep the first source occurrence of each ID, yielding 10,434 problems.
2. Reserve the union of all three archived ID sets. The main comparison supplies 195 test problems. Hold out another 63 IDs that occur only in the other runs.
3. Sort candidates by the SHA-256 digest of their UTF-8 ID. Screen theorem headers, outer type declarations, delimiter balance, the proof placeholder, URLs, at signs and control characters. [review.jsonl](review.jsonl) lists structural and text flags by ID. These are conservative heuristics.
4. Exclude exact matches on either side against reserved or previously accepted examples. The comparison normalizes Unicode to NFC, collapses whitespace and ignores the theorem name on the formal side. It does not detect all paraphrases, equivalent formulae or pretraining overlap.
5. Assign 256 validation problems and the remainder to training. [manifest.json](manifest.json) records counts, exclusions, the pinned revision and SHA-256 checksums.

Two test references remain unchanged for score replay. `lean_workbook_plus_43618` lacks a declaration colon and `lean_workbook_plus_62586` includes an extraneous `@above`. The viewer flags both. Inspect their effect before drawing conclusions. The test set is public, with archived outputs available, so it is unsuitable as a blind benchmark.

## Rebuild and verify

From the repository root, the following commands use a pinned public download with checksum verification. To work offline, pass `--source path/to/wkbk_1009.parquet` to the builder.

```bash
python -m pip install -r requirements-data.txt
python -m firma.build --out runs/rebuilt
python -c "from pathlib import Path; from firma.data import validate; print(validate(Path('runs/rebuilt')))"
python -m firma.data
```

Omitting `--out` rebuilds the bundled splits and manifest in place. The builder uses the committed run IDs. It cannot regenerate model predictions. After a deliberate data revision, run `python -m firma.site` with scoring dependencies installed to refresh the site.

## Archived runs

| File | Rows | Distinct IDs | What is preserved |
|---|---:|---:|---|
| [comparison.jsonl](comparison.jsonl) | 200 | 195 | Ordered predictions, four overlap metrics and generation time for each system |
| [ablation.jsonl](ablation.jsonl) | 50 | 33 | Ordered ID, level and historical mean scores for six configurations |
| [additional.jsonl](additional.jsonl) | 100 | 64 | Ordered IDs from the separate Lean-Workbook run |

`row` is one-based within an archive. The same `id` can occur more than once. `level` is the historical complexity label. It is not a newly assigned annotation. Each `models` entry in the comparison contains `formal_to_informal`, `informal_to_formal`, `f2i_bleu`, `f2i_rouge_l`, `i2f_bleu`, `i2f_rouge_l` and `generation_time` in seconds. The strings deliberately preserve prompts and empty outputs for reproducibility. Never use these predictions as reference labels. See [the audit](../results/AUDIT.md).

## Recover the earlier experiment separately

The earlier 702-row training export used inconsistent escaping, included unrelated text and paired some questions with different theorems. Its exact origin cannot be established from the export alone. The [AI4M ranked corpus](https://huggingface.co/datasets/AI4M/less-proofnet-lean4-ranked) is named in the paper, but its raw text is not distributed here.

The [legacy map](legacy-map.jsonl) identifies rows with a unique joint match on decoded theorem name and whitespace-normalized English in [UDACA/proofnet-v2-lean4](https://huggingface.co/datasets/UDACA/proofnet-v2-lean4/tree/46b2264c163cb178f441ebafb1c32d5d04bc27ce). A name alone is ambiguous. The map selects 182 distinct matches, marks 175 repeats, rejects 337 conflicting pairings and leaves eight rows unresolved. The repair substitutes both fields from that upstream Lean 4 record. Matching by name and text does not certify the original Lean code.

Both 244-row evaluation exports match [cat-searcher/minif2f-lean4](https://huggingface.co/datasets/cat-searcher/minif2f-lean4/tree/70a1249ce240667f6bcdd1ccd62f847f0e065d57) in full and in order. The reconstruction keeps the test problem `amc12b_2020_p21` and removes the duplicate English problem `amc12a_2020_p21` from validation.

```bash
python -m firma.legacy --out runs/legacy
```

This optional command downloads pinned upstream files into `cache/` and builds 182 training, 243 validation and 244 test pairs plus a duplicate log. Pass `--original path/to/math_alignment_dataset` to audit the old JSON arrays directly. The two procedures should yield identical split files. Upstream terms apply separately. The ProofNet files are drawn from benchmark splits, so this optional reconstruction must never be used for subsequent claims of held-out ProofNet performance.
