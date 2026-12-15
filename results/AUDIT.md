# FIRMA evaluation audit

## What the files establish

The [paper](https://aclanthology.org/2025.mathnlp-main.5.pdf) reports a 200-row Lean-Workbook comparison in Table 3. Recomputing all four directional metrics from the archived strings and pinned references reproduces all three aggregate scores. This checks scoring and aggregation. It does not reproduce model training or inference.

| System | Lean → English BLEU | ROUGE-L | English → Lean BLEU | ROUGE-L | Mean |
|---|---:|---:|---:|---:|---:|
| FIRMA, saved strings | 0.1651 | 0.3246 | 0.2816 | 0.4462 | 0.3044 |
| FIRMA, isolated completions | 0.2952 | 0.4761 | 0.4728 | 0.6597 | 0.4760 |
| FIRMA, isolated first occurrence per ID | 0.2991 | 0.4785 | 0.4786 | 0.6655 | 0.4804 |
| BFS-Prover-V1-7B, saved strings | 0.0113 | 0.1234 | 0.0307 | 0.1569 | 0.0806 |
| REAL-Prover, saved strings | 0.0012 | 0.0062 | 0.0022 | 0.0095 | 0.0048 |

Run `python -m firma.score`. The [full JSON](rescore.json) includes four views per model. `stored` averages the per-row scores. `raw_rescore` calculates them from saved strings. `completion_only` removes the matched FIRMA prompts. `first_per_id` uses the earliest row per problem after prompt removal, without selecting by score.

The scorer evaluates each reference and candidate separately with SacreBLEU 2.5.1, 13a tokenization, exponential smoothing and fixed four-gram order. It divides BLEU by 100. ROUGE-L is the F1 from rouge-score 0.1.2 with stemming. The overall score is the arithmetic mean of the four metric means. Empty answers receive zero. With fixed order, even an exact match shorter than four tokens can receive zero BLEU. The ROUGE tokenizer discards many mathematical symbols. These choices are retained for comparison with the archive.

## Findings that affect interpretation

- **Prompt leakage.** All 200 forward and 199 reverse FIRMA strings contained a matching source and delimiter. The remaining reverse output for `lean_workbook_plus_80237` lacked a recoverable boundary and counts as empty. Rescoring changes the aggregate by +0.1716. This difference comes from text processing alone. The two baseline strings are unchanged.
- **Dependence.** All five repeated comparison IDs occur in level 4. The 50 archived rows for that level represent 45 distinct problems. Repeated rows should not be treated as independent observations. A new significance analysis should use paired unique problems and report its sampling rule.
- **Missing baseline answers.** REAL-Prover had 186 blank forward and 188 blank reverse strings. Their cause cannot be established from saved strings. Check model-specific prompts, decoding, timeouts and task suitability before comparing systems again. The large improvement percentages are not reliable evidence of a model advantage.
- **Ablations.** The archived 50 rows contain 33 unique problems. The full configuration averages 0.3427. The available variant wrapper delegates both forward and generation directly to its base, bypassing the optional modules. It loads a separate base model for the variants. T5 and BART each have 100 empty outputs and are omitted from the reduced score archive. The reported component effects require a controlled rerun.
- **Run identity.** The additional 100 saved Lean-Workbook rows span 64 IDs with level counts 49, 9, 38 and 4. These counts differ from the 78, 0, 15 and 7 in Table 8. The appendices also describe different base models and evaluation sources. The release keeps the 100-row file as a separate ID list and makes no claim that it reconstructs Tables 1, 2, 5, 6 or 8.
- **Formal validity.** The paper’s historical references contain incomplete proofs. The [new proof collection](PROOFS.md) is evaluated separately from these scores. Fresh evaluations flag suspicious translations without executing generated code.

## Implementation scope

The public repository started at commit `661b47207c952042b069a5f47ab771cf1d9f1b66` with only a README and MIT license. The local research scripts contained multiple training and evaluation variants. The ablation entry point refers to `firma_model_lean.py` and `train_firma_lean.py`. Both scripts have since been recovered from the [original submission](../legacy/submission/). The trained 2025 checkpoint remains unavailable. The [historical code tests](LEGACY.md) reproduce a disconnected router, overlapping data splits on controlled inputs and silent fallback behavior. The recovered source alone cannot identify which version or settings produced the paper’s exact results. The [corrected Lean pipeline](REPAIRS.md) retains the original bidirectional GRU and expert mixture and restricts them to the source prompt. The table below describes the separate root-level reconstruction using Qwen, LoRA and bidirectional training.

| Legacy behavior observed | Current implementation |
|---|---|
| Missing file produced 10 dummy pairs | Missing, malformed, empty or overlapping input stops the run |
| Forward exception returned a zero loss | Errors propagate and non-finite loss or gradients stop training |
| Padding contributed to loss | Mask prompt and padding separately and supervise target EOS |
| Mixed source and target in auxiliary features | Route from the masked source prefix alone |
| Word substrings triggered difficulty labels | Use word boundaries and explicit mathematical symbols |
| Prompt removal depended on decoded string matches | Decode only continuation token IDs for new runs |
| Ablation switches bypassed all added modules | Disable individual operations on the same loaded checkpoint |
| Incomplete component saves | Save LoRA, source adapter, configuration and tokenizer together |

The reconstruction uses source attention with a causal mask, direction embeddings, and four small experts. The objective is translation cross-entropy plus 0.05 times a lexical complexity classification loss. It has no TreeLSTM, proof-dependency graph, differentiable verifier, round-trip loss or curriculum. Its hyperparameters are new defaults. It cannot serve as evidence for the historical component claims.

## Reproducibility record

The historical comparison was exported by joining the three model lists by row position after checking equal IDs and levels. The ablation export retains IDs, levels and stored per-configuration means. The third archive retains IDs only. The source SHA-256 values below identify the original files, which are separate from the processed files in the [data manifest](../data/manifest.json).

| Original file | SHA-256 |
|---|---|
| `comparison_detailed_20251002_080029.json` | `506921f0275007a45d4413b19dbaae2d119c58a592bc5123fc94f7e012476db3` |
| `ablation_detailed_20251002_103607.json` | `90260d7b13de6216dd198f0fb7c28d9d4b8c27abb1aedd712e4ef6f636b35d9a` |
| `detailed_results_20251002_072139.json` | `c53e40b7d7f9eede56dc1ad15028c12f72beedb3b742435cf0e56de52e55eca0` |
| `train_clean.json` | `525bdbd64692e6aab59d59cfcb38ddd9830d6c59fa4a7254c56547abe63a9a94` |

## Before making new performance claims

1. Recover the exact base and adapter revisions, tokenizer, split manifest, training log, decoding configuration and evaluation scripts. Check training overlap against the 195 unique test problems.
2. Rerun each system with appropriate prompt formatting, identical reference IDs and recorded error states. Report empty-answer rates separately from text scores.
3. For each ablation, compare matched checkpoints or retrain each variant with the same data and seeds. Record the enabled components and verify their effect on model activations.
4. Independently review theorem equivalence and domains. Record elaboration separately from completed proofs. Resolve the conflicting sample counts and decide whether a linked paper clarification is needed.
