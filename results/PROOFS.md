# What was verified

[Browse the explorer](https://smfatima3.github.io/FIRMA/#row-28) · [Proved pairs](../data/proved.jsonl) · [Proof source](../docs/Firma.lean) · [Per-problem decisions](../data/verification.jsonl)

The release contains 83 completed proofs on the 195 distinct test IDs. It also contains two formal counterexamples. All 85 declarations passed [AXLE’s Lean checker](https://api.axle.axiommath.ai/v1/docs/tools/check/) in the `lean-4.28.0` environment with Mathlib. The [verification record](lean.json) gives the source SHA-256, request ID, warnings and axiom dependencies. The check returned zero errors and zero failed declarations. Seven warnings concerned unused variables and one concerned tactic style. Retaining unused assumptions can matter for comparison with the original statement.

For each declaration, `#print axioms` reported a subset of `propext`, `Classical.choice` and `Quot.sound`. To reproduce the check, use the [Lake instructions](../README.md#what-lean-checked). The default Python check verifies consistency with the saved result. Passing `--lean` runs Lean again on the curated source. Neither path executes archived model outputs.

## How the problems are counted

| Status | Count | Interpretation |
|---|---:|---|
| `original` | 71 | Same theorem header and proposition up to whitespace |
| `notation` | 7 | Updated finite-sum syntax or qualified a Mathlib name |
| `revised` | 5 | Changed the formal specification and proved it |
| `counterexample` | 1 | Refuted the real interpretation of row 165 |
| `open` | 111 | No accepted proof here. Proposed edits still need checking |

Row 28 counts once under `original`. Its second declaration refutes the model’s complex-number interpretation. The row 165 counterexample uses x = −3, for which 28x² − 33x − 267 = 84. Its archived variable had no explicit domain. The updated pair states the negation over ℝ.

### Changes to mathematical statements

| Row | What changed |
|---:|---|
| 22 | Included the missing numerical sum 12,402 |
| 102 | Required an integer witness for evenness instead of allowing any real half |
| 110 | Bound a real variable and repaired a missing declaration colon |
| 118 | Grouped the sign constraint so the bound must hold for the chosen signs |
| 143 | Used real fractions and summed from 1 through n |

The English in the proved pairs describes the formal claim. This can be narrower than the original task. In row 71 a single exponent satisfies the formal statement, while the source asks for infinitely many. In row 44 the theorem only establishes positivity of a modulus. The source asks for its full range. These limitations are marked in the explorer. Lean checks neither translation fidelity nor whether a problem is well posed.

## Translation diagnostics

The original 195 reference declarations were screened in four batches with `import Mathlib` and `set_option autoImplicit false`, allowing their original unfinished bodies for this diagnostic only. Lean emitted errors on 47 distinct IDs, 33 of which first failed on obsolete finite-sum or product notation. The ledger records the first diagnostic per affected ID. An error-free declaration in that screen gives no proof credit.

For the 111 remaining open items, [Statements.lean](../docs/Statements.lean) asks Lean to elaborate the propositions using `#check`. All 111 type checks completed without errors. The [record](statements.json) maps source lines to comparison rows. To repeat this diagnostic after setting up Lake, run `lake env lean docs/Statements.lean`. Unused hypothesis warnings are expected in a type-only check. This step makes no claim about truth or equivalence to English.

On the first saved reverse answer per ID, after removing the input prompt, the following review flags can overlap.

| Flag | Count |
|---|---:|
| Explicit number-domain symbol sets differ | 69 |
| Counts of logical symbols differ | 80 |
| Unfinished proof marker | 177 |
| Text after a proof marker | 53 |
| No assignment token | 19 |
| No recoverable answer | 1 |

[The checks](../firma/diagnostics.py) compare explicit symbols, including number-type names and logical connectives. A missing body is expected for a statement-only translation. A type inferred by Lean can trigger a flag, while a changed constant or a swapped variable can go undetected. Fresh prediction reports include counts and IDs. An empty flag list does not certify a proof.

These are post-publication checks on a public test set. No checkpoint was retrained. The proof selection was guided by feasibility and is unsuitable for estimating model success. The [paper comparison](AUDIT.md) continues to use the original historical inputs.
