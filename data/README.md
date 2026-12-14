# FIRMA data card

These files support two different uses. The ordered archives let readers inspect the 2025 experiments. The split files provide a new starting point for training a translator without repeating known evaluation problems. The exact historical training split is unknown.

## Paired statements

| File | Rows | Selection |
|---|---:|---|
| [train.jsonl](train.jsonl) | 9,511 | Remaining eligible problems after validation selection |
| [valid.jsonl](valid.jsonl) | 256 | First eligible problems ordered by the SHA-256 of the ID |
| [test.jsonl](test.jsonl) | 195 | First occurrence of each distinct ID in the main comparison |
| [proved.jsonl](proved.jsonl) | 83 | Complete verified declarations with new English readings, drawn from the test set |
| [verification.jsonl](verification.jsonl) | 195 | Proof status, repairs and review flags by ID and original comparison row |

Each pair has an upstream `id`, a zero-based `source_row`, a Lean `formal` field and an `informal` text field. For translation the formal side ends at the proposition. These statement fragments are prompts or targets, not standalone Lean files. The proved subset contains full declarations for use with `import Mathlib`. Keep the proved subset out of training when evaluating on the test set.

The [proof report](../results/PROOFS.md) distinguishes original statements, notation repairs, revised claims and counterexamples. Open candidates require review and can still be invalid or under-specified. Use the [historical records](history/) only for score replay. They retain the original incomplete text verbatim.

## Source and transformations

The source is [internlm/Lean-Workbook](https://huggingface.co/datasets/internlm/Lean-Workbook/tree/2e066e310b2c6d2c27616927ae131f82901c8f1c), file `wkbk_1009.parquet`. Credit goes to the authors of [Lean Workbook](https://arxiv.org/abs/2406.03847). The upstream dataset card lists [Apache 2.0](LICENSE-Apache-2.0.txt). Changes in this distribution include selecting rows, dropping tactics and metadata, renaming fields, partitioning and converting to JSONL. Original source IDs are preserved. Model-generated strings have separate provenance and are not ground truth.

The builder applies the following procedure.

1. Start with 25,214 upstream rows. Keep 18,985 marked `proved`. Repeated IDs must agree on their paired text after normalization. Keep the first source occurrence of each ID, yielding 10,434 problems.
2. Reserve the union of all three archived ID sets. The main comparison supplies 195 test problems. Hold out another 63 IDs that occur only in the other runs.
3. Sort candidates by the SHA-256 digest of their UTF-8 ID. Screen theorem headers, outer type declarations, delimiter balance, unfinished proof text, URLs, at signs and control characters. [review.jsonl](review.jsonl) lists structural and text flags by ID. These are conservative heuristics.
4. Exclude exact matches on either side against reserved or previously accepted examples. The comparison normalizes Unicode to NFC, collapses whitespace and ignores the theorem name on the formal side. It does not detect all paraphrases, equivalent formulae or pretraining overlap.
5. Assign 256 validation problems and the remainder to training. [manifest.json](manifest.json) records counts, exclusions, the pinned revision and SHA-256 checksums.

The active test split applies the edits in `verification.jsonl` after split selection. For example, row 110 now binds the polynomial variable, and row 170 drops an unrelated forum marker. Training ID `lean_workbook_plus_63077` now has a translation of its proposition in place of a forum reply. ID `lean_workbook_plus_13305` omits an unrelated parenthetical comment. All three translation splits omit unfinished proof bodies. Entries marked `proved` upstream describe the source dataset. Only the separate proof collection has passed the checks recorded here. The public test set is unsuitable as a blind benchmark.

## Rebuild and verify

From the repository root, the following commands use a pinned public download with checksum verification. To work offline, pass `--source path/to/wkbk_1009.parquet` to the builder.

```bash
python -m pip install -r requirements-data.txt
python -m firma.build --out runs/rebuilt
python -c "from pathlib import Path; from firma.data import validate; print(validate(Path('runs/rebuilt')))"
python -m firma.data
```

Omitting `--out` rebuilds the bundled splits and manifest in place. The builder uses the committed run IDs, verification edits and proof collection. It cannot regenerate model predictions. After a deliberate data revision, run `python -m firma.site` with scoring dependencies installed to refresh the site.

## Archived runs

| File | Rows | Distinct IDs | What is preserved |
|---|---:|---:|---|
| [comparison.jsonl.gz](history/comparison.jsonl.gz) | 200 | 195 | Ordered predictions, four overlap metrics and generation time for each system |
| [ablation.jsonl](ablation.jsonl) | 50 | 33 | Ordered ID, level and historical mean scores for six configurations |
| [additional.jsonl](additional.jsonl) | 100 | 64 | Ordered IDs from the separate Lean-Workbook run |

`row` is one-based within an archive. The same `id` can occur more than once. `level` is the historical complexity label. It is not a newly assigned annotation. Each `models` entry in the comparison contains `formal_to_informal`, `informal_to_formal`, `f2i_bleu`, `f2i_rouge_l`, `i2f_bleu`, `i2f_rouge_l` and `generation_time` in seconds. The strings deliberately preserve prompts and empty outputs for reproducibility. Never use these predictions as reference labels. See [the audit](../results/AUDIT.md).

## Recover the earlier experiment separately

The [2025 export](../legacy/submission/math_alignment_dataset/) is now preserved with [the original code](../legacy/README.md). All three early split files match their [recovered Mini copies](../legacy/recovered/mini/math_alignment_dataset/) byte for byte. They contain the historical input text, including incomplete proofs and inconsistent encodings. They are separate from the active translation and proof splits. The procedure below reconstructs a reviewed subset using pinned public sources. See the [historical test report](../results/LEGACY.md) for what was checked.

The earlier 702-row training export used inconsistent escaping, included unrelated text and paired some questions with different theorems. Its exact origin cannot be established from the export alone. The [AI4M ranked corpus](https://huggingface.co/datasets/AI4M/less-proofnet-lean4-ranked) is named in the paper, but its raw text is not distributed here.

The [legacy map](legacy-map.jsonl) identifies rows with a unique joint match on decoded theorem name and whitespace-normalized English in [UDACA/proofnet-v2-lean4](https://huggingface.co/datasets/UDACA/proofnet-v2-lean4/tree/46b2264c163cb178f441ebafb1c32d5d04bc27ce). A name alone is ambiguous. The map selects 182 distinct matches, marks 175 repeats, rejects 337 conflicting pairings and leaves eight rows unresolved. The repair substitutes both fields from that upstream Lean 4 record. Matching by name and text does not certify the original Lean code.

Both 244-row evaluation exports match [cat-searcher/minif2f-lean4](https://huggingface.co/datasets/cat-searcher/minif2f-lean4/tree/70a1249ce240667f6bcdd1ccd62f847f0e065d57) in full and in order. The reconstruction keeps the test problem `amc12b_2020_p21` and removes the duplicate English problem `amc12a_2020_p21` from validation.

```bash
python -m firma.legacy --out runs/legacy
```

This optional command downloads pinned upstream files into `cache/` and builds 182 training, 243 validation and 244 test pairs plus a duplicate log. Pass `--original path/to/math_alignment_dataset` to audit the old JSON arrays directly. The two procedures should yield identical split files. Upstream terms apply separately. The ProofNet files are drawn from benchmark splits, so this optional reconstruction must never be used for subsequent claims of held-out ProofNet performance.
