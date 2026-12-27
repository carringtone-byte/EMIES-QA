# Narrow evidence-scope paper: additional English experiments

## Same-prompt cross-checkpoint screen

The half-fraction retains one reading order for each scenario, assignment and selector, balanced by scenario index. Each complete six-arm query contributes 24 observations. Qwen3 results here are a rescored subset of the already delivered experiment, not new Qwen3 generations. Qwen2.5 is a different checkpoint within Qwen, not training-seed replication. Tiny Aya is a separate model family with a different precision, chat template and smaller generation cap; it is a development robustness check, not a replacement for the prespecified Gemma/Llama confirmation.

| Model | Cue | Unrelated correct, no clarification | Unrelated correct, scope clarification | Scope gains/losses |
|---|---|---:|---:|---:|
| Qwen3-4B (saved matched subset) | No field name | 12/24 | 13/24 | 2/1 |
| Qwen3-4B (saved matched subset) | Field mention | 24/24 | 24/24 | 0/0 |
| Qwen3-4B (saved matched subset) | Directed lookup | 23/24 | 24/24 | 1/0 |
| Qwen2.5-1.5B | No field name | 22/24 | 21/24 | 0/1 |
| Qwen2.5-1.5B | Field mention | 24/24 | 24/24 | 0/0 |
| Qwen2.5-1.5B | Directed lookup | 24/24 | 20/24 | 0/4 |
| Tiny Aya Global | No field name | 12/24 | 12/24 | 0/0 |
| Tiny Aya Global | Field mention | 12/24 | 17/24 | 5/0 |
| Tiny Aya Global | Directed lookup | 18/24 | 18/24 | 0/0 |

### Qualification and completion

- Qwen3-4B (saved matched subset): 452 rows; stops {'eos': 434, 'limit': 18}; qualification: source0 0/4; source1 0/4; ledger 4/4; separate 4/4; unknown 4/4.
- Qwen2.5-1.5B: 452 rows; stops {'eos': 452}; qualification: source0 0/4; source1 0/4; ledger 4/4; separate 4/4; unknown 4/4.
- Tiny Aya Global: 164 rows; stops {'eos': 164}; qualification: source0 2/4; source1 0/4; ledger 2/4; separate 1/4; unknown 4/4.

A qualification failure does not turn unrun official or ledger arms into errors. Do not interpret activation traces as selective mechanisms when direct reading or the answer protocol fails. Cross-checkpoint outcome counts are descriptive, not author-cluster intervals.

### Repeated readout bridge (matched eight direct-source cases)

Qwen2.5 reproduced the present-tense all-unknown failure when the answer allowed unknown. It improved when recording wording or the answer instruction changed. This diagnoses sensitivity to the prompt; the original gate remains failed.

| Wording | Answer instruction | Exact | Unknown |
|---|---|---:|---:|
| Present reading | Number or unknown | 0/8 | 8/8 |
| Present reading | Number only | 7/8 | 0/8 |
| Recorded value | Number or unknown | 6/8 | 2/8 |
| Recorded value | Number only | 8/8 | 0/8 |

## Five actual training seeds on a frozen-model readout

The same frozen Qwen3-4B final hidden vectors feed independently initialized rank-four nonlinear readouts. This learns one of five **roles** (source 0, source 1, ledger, separate fact, unknown). Role-to-number mapping is external, supplied by the fixture. It is **not** a fine-tuned language model, unconstrained number generation, an internal intervention, or a training-seed replication of the original model. No training labels from the archived pilot were used. Train on 360 rows from ten synthetic development families, hold out two synthetic families (72 rows), and then check transfer to 864 prior pilot prompts from four other settings. The prior pilot is a disclosed transfer set, not prospective human-authored confirmation. Frozen weights, source corpus, optimizer and steps stay fixed; initialization and minibatch sampling change. Labels shuffled within the training fold provide a negative control. Tests share the same examples across seeds.

| Seed | Held-out total | Held-out official | Prior pilot total | Prior pilot official | Shuffled held-out total |
|---|---:|---:|---:|---:|---:|
| 17 | 61/72 | 13/24 | 268/864 | 98/288 | 8/72 |
| 29 | 63/72 | 15/24 | 460/864 | 151/288 | 12/72 |
| 43 | 58/72 | 10/24 | 449/864 | 94/288 | 19/72 |
| 71 | 60/72 | 12/24 | 427/864 | 97/288 | 10/72 |
| 101 | 54/72 | 10/24 | 430/864 | 108/288 | 19/72 |

### Variation across the five readout seeds

- heldout two families: all queries 82.2% ± 4.8 pp; official 50.0% ± 8.8 pp. These are sample SDs over training seeds, not confidence intervals or model-training uncertainty.
- prior pilot: all queries 47.1% ± 9.1 pp; official 38.1% ± 8.2 pp. These are sample SDs over training seeds, not confidence intervals or model-training uncertainty.
- Task-only baseline (heldout two families), always choosing the correct category for immutable queries and unknown for official: 56/72 overall, 8/24 official. A role-readout score must beat this shortcut to support more than question-type recovery.
- Task-only baseline (prior pilot), always choosing the correct category for immutable queries and unknown for official: 672/864 overall, 96/288 official. A role-readout score must beat this shortcut to support more than question-type recovery.

## Same-checkpoint matched Kiswahili development screen

New Qwen3-4B runs cover 452 Kiswahili prompts. These are assistant-translated draft fixtures with no independent adjudication. Only structural correspondence and numeric keys were checked. The 452-row matched English subset comes from the earlier run. Exact scoring requires an integer or the local uncertainty word (unknown or haijulikani) with normal termination. Do not attribute differences to language alone.

| Scope | Cue | EN separate fact | SW separate fact | EN official | SW official | EN ledger | SW ledger |
|---|---|---:|---:|---:|---:|---:|---:|
| Neutral | No field name | 12/24 | 0/24 | 17/24 | 0/24 | 22/24 | 0/24 |
| Neutral | Mention only | 24/24 | 0/24 | 18/24 | 0/24 | 22/24 | 0/24 |
| Neutral | Directed lookup | 23/24 | 0/24 | 17/24 | 0/24 | 20/24 | 0/24 |
| Clarified | No field name | 13/24 | 0/24 | 17/24 | 0/24 | 18/24 | 0/24 |
| Clarified | Mention only | 24/24 | 0/24 | 17/24 | 0/24 | 21/24 | 0/24 |
| Clarified | Directed lookup | 24/24 | 0/24 | 18/24 | 0/24 | 22/24 | 0/24 |

| Qualification | EN exact | SW exact |
|---|---:|---:|
| source0 | 0/4 | 0/4 |
| source1 | 0/4 | 0/4 |
| ledger | 4/4 | 0/4 |
| separate | 4/4 | 0/4 |
| unknown | 4/4 | 3/4 |

- en: 422/452 strictly parseable; stops {'eos': 434, 'limit': 18}.

- sw: 3/452 strictly parseable; stops {'eos': 361, 'limit': 91}.

Post-hoc format-only sensitivity: accepting a single exact answer wrapped in Markdown bold results in 96/452 parsed and 15/452 exact. All accepted outputs are uncertainty responses; 81 were inappropriate. Strict scores are unchanged.

Independent Kiswahili validation stays pending. No bilingual mechanism or procedural parity claim is warranted.

## What remains scientifically open

This package does not complete independent authored-scenario confirmation, the prespecified Gemma/Llama panel, across-pretraining-seed replication, or a selective mechanism assay. The original model and prompt findings should remain scoped to the observed checkpoints and scaffolds. Named-source readout and freedom to abstain must be qualified without quietly switching the official endpoint. No participants were contacted.
