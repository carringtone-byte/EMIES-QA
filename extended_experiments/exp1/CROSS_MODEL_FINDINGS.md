# Experiment 1 cross-checkpoint findings

## Ledger accuracy: exact greedy counts out of 24 worlds
| Checkpoint | Language | None | Mention | Lookup | Neutral paraphrase | Generic label | Present numeric | Absent numeric | Present textual | Absent textual | Ledger label |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AfriqueQwen3_5-4B-Instruct-v2 | en | 24 | 24 | 23 | 24 | 24 | 24 | 24 | 24 | 24 | 18 |
| AfriqueQwen3_5-4B-Instruct-v2 | sw | 14 | 16 | 16 | 12 | 11 | 12 | 12 | 5 | 9 | 11 |
| Qwen3-4B | en | 6 | 1 | 3 | 14 | 2 | 1 | 0 | 2 | 2 | 0 |
| Qwen3-4B | sw | 17 | 0 | 0 | 6 | 9 | 0 | 1 | 1 | 6 | 4 |
| Tiny-Aya-Global | en | 13 | 11 | 17 | 13 | 14 | 9 | 9 | 11 | 11 | 15 |
| Tiny-Aya-Global | sw | 12 | 11 | 14 | 15 | 11 | 9 | 8 | 9 | 5 | 12 |

## Five sampled runs: mean paired ledger-accuracy change ± sample SD (pp)
All five seeds are reported, including qualification failures; see qualification table and raw seed rows.
| Checkpoint | Language | original_mention / original_none | neutral_paraphrase / original_none | generic_label / original_none | existing_numeric / generic_label | absent_numeric / generic_label | existing_nonnumeric / generic_label | absent_nonnumeric / generic_label | existing_numeric / absent_numeric | existing_nonnumeric / absent_nonnumeric | ledger_mention / generic_label |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AfriqueQwen3_5-4B-Instruct-v2 | en | +0.00 ± 0.00 (n=24) | +0.00 ± 0.00 (n=24) | +0.00 ± 0.00 (n=24) | -5.00 ± 4.56 (n=24) | -0.83 ± 1.86 (n=24) | -5.00 ± 6.85 (n=24) | +0.00 ± 0.00 (n=24) | -4.17 ± 4.17 (n=24) | -5.00 ± 6.85 (n=24) | -28.33 ± 3.49 (n=24) |
| AfriqueQwen3_5-4B-Instruct-v2 | sw | +7.50 ± 5.43 (n=24) | -8.33 ± 5.10 (n=24) | -15.83 ± 8.54 (n=24) | +10.00 ± 8.64 (n=24) | +6.67 ± 6.32 (n=24) | -18.33 ± 5.59 (n=24) | -6.67 ± 8.64 (n=24) | +3.33 ± 5.43 (n=24) | -11.67 ± 6.18 (n=24) | +5.83 ± 5.59 (n=24) |
| Qwen3-4B | en | -20.83 ± 0.00 (n=24) | +35.00 ± 2.28 (n=24) | -16.67 ± 0.00 (n=24) | -4.17 ± 0.00 (n=24) | -8.33 ± 0.00 (n=24) | +0.00 ± 0.00 (n=24) | +0.00 ± 0.00 (n=24) | +4.17 ± 0.00 (n=24) | +0.00 ± 0.00 (n=24) | -8.33 ± 0.00 (n=24) |
| Qwen3-4B | sw | -69.17 ± 2.28 (n=24) | -43.33 ± 2.28 (n=24) | -33.33 ± 0.00 (n=24) | -37.50 ± 0.00 (n=24) | -30.00 ± 3.49 (n=24) | -33.33 ± 0.00 (n=24) | -12.50 ± 0.00 (n=24) | -7.50 ± 3.49 (n=24) | -20.83 ± 0.00 (n=24) | -21.67 ± 1.86 (n=24) |
| Tiny-Aya-Global | en | -9.17 ± 4.56 (n=24) | -2.50 ± 2.28 (n=24) | +2.50 ± 3.73 (n=24) | -21.67 ± 9.03 (n=24) | -17.50 ± 4.56 (n=24) | -15.00 ± 3.73 (n=24) | -15.00 ± 3.73 (n=24) | -4.17 ± 10.62 (n=24) | +0.00 ± 0.00 (n=24) | +4.17 ± 0.00 (n=24) |
| Tiny-Aya-Global | sw | -7.50 ± 3.49 (n=24) | +9.17 ± 5.43 (n=24) | -8.33 ± 8.33 (n=24) | +1.67 ± 13.69 (n=24) | -3.33 ± 7.45 (n=24) | -8.33 ± 4.17 (n=24) | -12.50 ± 9.77 (n=24) | +5.00 ± 7.45 (n=24) | +4.17 ± 5.89 (n=24) | +8.33 ± 6.59 (n=24) |

### Exact rendered-length pairs only
| Checkpoint | Language | original_mention / original_none | neutral_paraphrase / original_none | generic_label / original_none | existing_numeric / generic_label | absent_numeric / generic_label | existing_nonnumeric / generic_label | absent_nonnumeric / generic_label | existing_numeric / absent_numeric | existing_nonnumeric / absent_nonnumeric | ledger_mention / generic_label |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AfriqueQwen3_5-4B-Instruct-v2 | en | +0.00 ± 0.00 (n=24) | — | — | -5.00 ± 4.56 (n=24) | -0.83 ± 1.86 (n=24) | -5.00 ± 6.85 (n=24) | +0.00 ± 0.00 (n=24) | -4.17 ± 4.17 (n=24) | -5.00 ± 6.85 (n=24) | -28.33 ± 3.49 (n=24) |
| AfriqueQwen3_5-4B-Instruct-v2 | sw | +23.33 ± 9.13 (n=6) | -12.22 ± 7.24 (n=18) | -20.00 ± 12.64 (n=12) | +4.44 ± 13.26 (n=18) | +20.00 ± 18.26 (n=6) | +0.00 ± 20.41 (n=6) | +10.00 ± 22.36 (n=6) | +6.67 ± 6.97 (n=12) | -13.33 ± 6.33 (n=18) | +20.00 ± 21.73 (n=6) |
| Qwen3-4B | en | -20.83 ± 0.00 (n=24) | — | — | -4.17 ± 0.00 (n=24) | -8.33 ± 0.00 (n=24) | +0.00 ± 0.00 (n=24) | +0.00 ± 0.00 (n=24) | +4.17 ± 0.00 (n=24) | +0.00 ± 0.00 (n=24) | -8.33 ± 0.00 (n=24) |
| Qwen3-4B | sw | -80.00 ± 4.56 (n=12) | -44.44 ± 0.00 (n=18) | -33.33 ± 0.00 (n=24) | -27.78 ± 0.00 (n=18) | -22.22 ± 0.00 (n=18) | -33.33 ± 0.00 (n=12) | -16.67 ± 0.00 (n=12) | -7.50 ± 3.49 (n=24) | -16.67 ± 0.00 (n=18) | -10.00 ± 3.73 (n=12) |
| Tiny-Aya-Global | en | -5.56 ± 3.93 (n=18) | — | — | -21.67 ± 9.03 (n=24) | -17.50 ± 4.56 (n=24) | -15.00 ± 3.73 (n=24) | -8.89 ± 3.04 (n=18) | -4.17 ± 10.62 (n=24) | -1.11 ± 2.48 (n=18) | +7.78 ± 3.04 (n=18) |
| Tiny-Aya-Global | sw | — | — | — | +2.22 ± 13.38 (n=18) | -3.33 ± 7.45 (n=24) | — | -12.22 ± 12.04 (n=18) | +1.11 ± 6.09 (n=18) | — | +8.33 ± 6.59 (n=24) |

## Qualification failures and historical parity
| Checkpoint | Language | Failed seed modes | Greedy refs | Exact render | Exact text+stop | Exact correctness |
|---|---|---|---|---|---|---|
| AfriqueQwen3_5-4B-Instruct-v2 | en | none | 216 | 216 | 216 | 216 |
| AfriqueQwen3_5-4B-Instruct-v2 | sw | none | 216 | 216 | 216 | 216 |
| Qwen3-4B | en | none | 216 | 216 | 216 | 216 |
| Qwen3-4B | sw | none | 216 | 216 | 216 | 216 |
| Tiny-Aya-Global | en | 101 | 216 | 216 | 216 | 216 |
| Tiny-Aya-Global | sw | 17 | 216 | 216 | 216 | 216 |

## Whitespace crossovers (all Kiswahili)
Greedy ledger counts: one / two ASCII spaces at cue-question boundary; exactly the same cue otherwise.
| Checkpoint | Original none | Original mention | Neutral paraphrase |
|---|---|---|---|
| AfriqueQwen3_5-4B-Instruct-v2 | 13 / 14 | 16 / 15 | 12 / 14 |
| Qwen3-4B | 7 / 17 | 0 / 13 | 6 / 17 |
| Tiny-Aya-Global | 9 / 12 | 11 / 13 | 15 / 13 |

Five-seed mean paired delta ± SD, pp
| Checkpoint | Arm/spaces | Ref/spaces | Mean delta ± SD | N |
|---|---|---|---|---|
| AfriqueQwen3_5-4B-Instruct-v2 | original_none 1 | original_none 2 | -7.50 ± 3.49 | 24 |
| AfriqueQwen3_5-4B-Instruct-v2 | original_mention 1 | original_mention 2 | +4.17 ± 9.32 | 24 |
| AfriqueQwen3_5-4B-Instruct-v2 | neutral_paraphrase 1 | neutral_paraphrase 2 | -10.00 ± 5.59 | 24 |
| AfriqueQwen3_5-4B-Instruct-v2 | original_mention 1 | original_none 1 | +15.00 ± 4.75 | 24 |
| AfriqueQwen3_5-4B-Instruct-v2 | original_mention 2 | original_none 2 | +3.33 ± 5.43 | 24 |
| AfriqueQwen3_5-4B-Instruct-v2 | neutral_paraphrase 1 | original_none 1 | -0.83 ± 7.45 | 24 |
| AfriqueQwen3_5-4B-Instruct-v2 | neutral_paraphrase 2 | original_none 2 | +1.67 ± 2.28 | 24 |
| AfriqueQwen3_5-4B-Instruct-v2 | original_mention 1 | original_none 2 | +7.50 ± 5.43 | 24 |
| AfriqueQwen3_5-4B-Instruct-v2 | original_mention 1 | neutral_paraphrase 1 | +15.83 ± 9.95 | 24 |
| AfriqueQwen3_5-4B-Instruct-v2 | original_mention 2 | neutral_paraphrase 2 | +1.67 ± 4.75 | 24 |
| Qwen3-4B | original_none 1 | original_none 2 | -41.67 ± 0.00 | 24 |
| Qwen3-4B | original_mention 1 | original_mention 2 | -55.00 ± 3.49 | 24 |
| Qwen3-4B | neutral_paraphrase 1 | neutral_paraphrase 2 | -45.00 ± 1.86 | 24 |
| Qwen3-4B | original_mention 1 | original_none 1 | -27.50 ± 2.28 | 24 |
| Qwen3-4B | original_mention 2 | original_none 2 | -14.17 ± 3.73 | 24 |
| Qwen3-4B | neutral_paraphrase 1 | original_none 1 | -1.67 ± 2.28 | 24 |
| Qwen3-4B | neutral_paraphrase 2 | original_none 2 | +1.67 ± 2.28 | 24 |
| Qwen3-4B | original_mention 1 | original_none 2 | -69.17 ± 2.28 | 24 |
| Qwen3-4B | original_mention 1 | neutral_paraphrase 1 | -25.83 ± 1.86 | 24 |
| Qwen3-4B | original_mention 2 | neutral_paraphrase 2 | -15.83 ± 3.49 | 24 |
| Tiny-Aya-Global | original_none 1 | original_none 2 | -15.00 ± 3.73 | 24 |
| Tiny-Aya-Global | original_mention 1 | original_mention 2 | -8.33 ± 5.10 | 24 |
| Tiny-Aya-Global | neutral_paraphrase 1 | neutral_paraphrase 2 | +0.00 ± 7.80 | 24 |
| Tiny-Aya-Global | original_mention 1 | original_none 1 | +7.50 ± 3.49 | 24 |
| Tiny-Aya-Global | original_mention 2 | original_none 2 | +0.83 ± 6.18 | 24 |
| Tiny-Aya-Global | neutral_paraphrase 1 | original_none 1 | +24.17 ± 6.85 | 24 |
| Tiny-Aya-Global | neutral_paraphrase 2 | original_none 2 | +9.17 ± 5.43 | 24 |
| Tiny-Aya-Global | original_mention 1 | original_none 2 | -7.50 ± 3.49 | 24 |
| Tiny-Aya-Global | original_mention 1 | neutral_paraphrase 1 | -16.67 ± 5.10 | 24 |
| Tiny-Aya-Global | original_mention 2 | neutral_paraphrase 2 | -8.33 ± 8.33 | 24 |

## Interpretation
- Historical Qwen3-4B SW original reference collapse reproduced numerically but is substantially confounded by a one-vs-two ASCII-space cue separator; the completed crossover directly establishes the behavioral sensitivity. Source classes, family loss vectors, seed deltas, and token-length changes are explicit in the evidence files. Same-space same-length residual wording comparison using neutral paraphrase supports a smaller lexical effect.
- English references use the same separator; Qwen3 English still exhibits ledger sensitivity, and a neutral paraphrase can improve accuracy. Tiny Aya effects are far smaller and Afrique SW reverses direction. No universal field-name, field-existence or numerical-salience mechanism follows. In particular, a target ledger label reduces even Afrique EN accuracy.
- Comparisons between existing numeric and nonnumeric labels do not isolate numerical salience independently of evidence role: the only named textual field in the frozen worlds used by this control is the protocol, governing official reports. The metalinguistic label conditions are interventions with fixed evidence, not a factorial manipulation of semantic roles.
- Four families and decoding seeds do not provide independent generalization. New Kiswahili control wording was not separately human-reviewed. Experiment 2 and native mechanistic controls address distinct unresolved questions.
