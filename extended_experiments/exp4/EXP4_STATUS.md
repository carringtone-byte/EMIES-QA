# Experiment 4 — prospective attribution and selective recipient-value recovery
## Status | 27 December 2026

**Scientific status: not yet executed on the new independent evaluation families.** The bilingual human-review requirement and affordable/pinned native execution remain gates. The protocol, tokenizer-only structural matching, source code, and engineering tests are complete enough to start a reviewed run. No positive or negative scientific recovery finding is claimed.

## Scientific design (locked before any new-family inference)

Eight development family IDs F00, F03, F05, F07, F10, F13, F16, F18; twelve independent held-out IDs F01, F02, F04, F06, F08, F09, F11, F12, F14, F15, F17, F19. Recipient mention cue and neutral donor have the same reporting rule, source assignment, question and structural scenario; all four recorded donor values are disjoint from all four recipient values. A second disjoint donor in the same mention condition is the control. Both licensed source mappings and value-bank directions are traversed in a prespecified counterbalanced order. Choose the first strictly aligned candidate pair per family, independent of model outcomes; retain all alignment exclusions. The first pair per family is the default compute budget, not the full world expansion.

The outcome is complete grammar-constrained native answer generation across the ledger, official and unrelated fact questions. All 0–99 numerical continuations are legal; the decoder is not restricted to correct or candidate values. Store the exact string, token IDs, EOS/termination and seed. Greedy plus five fixed decoding seeds 17, 29, 43, 71, 101 at temperature .35, no top-k or top-p restriction. Repeated seeds are within-family sampling variability, not independent checkpoints.

Primary selective recovery: recipient mention baseline ledger incorrect, official and unrelated report correct; patched ledger equals recipient value while other two remain correct. Strict interference-eligible stratum additionally requires all three recipient neutral reports correct and all three donor neutral reports correct (same exact matched cue and own-context values). Donor mention and same-condition patch serve as controls. Keep donor leakage, collateral errors, joint correctness, strict and broad recovery, candidate margin changes, identity/full teacher controls and every failed/unaligned result. Exact candidate margin includes EOS probability and the union of all eight stated disjoint values plus 0.

Development-only selector: candidate cuts at quarter/midpoint/three-quarter of native layers, exactly three nonnumeric structurally homologous context slots, excluding value tokens and immediate neighbors, question and answer prefix. Four-node signed integrated gradient oriented toward increasing correct recipient score versus local gradient, activation delta norm and five predetermined random masks. No held-out full-swap effect or gradient in selection. Separate equal attribution-call compute challenge allocates signed 4 backwards, local 1 backward plus 3 exact development score replays, norm/random 4 exact development score replays; count actual forward/backward groups, cache calls and times, no assertion of identical FLOPs. An additional same-midpoint cut stratum holds layer fixed and compares three positions. Seal policy and all hashes before held-out execution.

All selector comparisons matched on the same pair and seed, then averaged per independent family. Paired bootstrap (10,000 resamples) and exact family-level sign-flips; greedy primary and five-seed sampling sensitivity separate. Unqualified models or missing native weights are explicitly absent/ineligible, not negative results. Same-condition donor selective recovery is assessed against treatment in the common family/seed support.

## Tokenization-only coverage

Strict total rendered token equality for all three questions and recipient/neutral donor/same-condition donor, plus exact structural token alignment. No model inference was performed on these data.

| Tokenizer | Neutral candidate list | SW development | SW held-out | EN development | EN held-out |
|---|---|---:|---:|---:|---:|
| Tiny Aya native | original + first neutral alternatives | 0/8 | 0/12 | 8/8 | 10/12 |
| Qwen3 tokenizer proxy | original + first neutral alternatives | 1/8 | 1/12 | 8/8 | 10/12 |
| Tiny Aya native | extended draft neutral alternatives | 7/8 | 11/12 | 8/8 | 12/12 |
| exact pinned Qwen3-4B tokenizer (parent verified) | extended draft neutral alternatives | 4/8 | 7/12 | 8/8 | 12/12 |

The exact Qwen3-4B tokenization preflight reproduces proxy alignment (32/64 eligible development pairs, 56/96 held-out pairs in SW, all EN). Aya extended SW 56/64 and 88/96 eligible pairs. The exact matched phrase list is recorded in SELECTED_NEUTRAL_REVIEW_CANDIDATES.csv and the separate review supplement. None of the newly authored longer cues is approved merely by tokenizer matching.

An additional 11-variant output-blind punctuation/locative/adverb supplement solves all remaining model-family SW strict alignment gaps in the tokenizer-only test (Qwen3 proxy, Tiny Aya exact tokenizer). It remains **separate and draft**, needs separate exact human review and exact Qwen3-4B confirmation. Punctuation changes can themselves drive model behavior; this is a sensitivity registration, not an extension of a semantic-only primary result. Literal instruction→cue and cue→question borders are a single ASCII space in both contexts; cue punctuation and tokenization recorded.

## Engineering verification (not study inference)

- Six model-independent unit tests pass, covering exact aligned slots, safe alias exclusion, dev/holdout contamination checks, source leakage classes, strict recovery, and matched family inference.
- Random-initialized tiny Qwen3 engineering fixture: full register → calibrate → seal → held-out fixture → summary passed. Direct and shared score backends each measured 42/42 fixture rows (7 methods × six modes). Full same-cut sensitivity measured 84/84 fixture rows (14 selectors × six modes). This is machinery validation; random-weight synthetic results must never be included in scientific tables.
- Exact differentiable shared prefix/suffix cache gradient: random Qwen3 and mixed full/sliding Cohere2 models, 20 engineering parity records across cuts, interpolation endpoints/interior and partial masks; candidate LP errors zero, maximum relative gradient error ~1.53×10^-6. One shared prompt suffix forward and margin backward, candidate tails only. Real-model exact LP and gradient gate still required.
- Exact native cache-assisted candidate state capture: random Qwen3 and Cohere2 engineering LP error zero, residual max difference ≤3.73×10^-9. Optional backend requires first development family full candidate native parity and subsequent direct gold-candidate parity, with all audit failures retained. No scientific acceleration claim before actual native verification.
- Real cached Tiny Aya BF16 native CPU old-pair engineering attempt (not new independent family): exact checkpoint loaded in 3.55 s, 36 layers, cut18, 566 rendered prompt tokens, two actual full native prompt-state captures in 459.27 seconds. This host supports AVX2, not efficient native BF16 compute. Parent stopped after bounded prompt capture step; no completed candidate LP or gradient parity, no new scientific outputs. RAM released. Actual event log preserved under aya_old_pair_engineering/events.jsonl. This establishes an execution bottleneck, not a failed scientific mechanism.

## Remaining execution gates

1. Actual human linguistic review of the independent bilingual templates and exact selected neutral variants. Historical internal staff review of the previously published dataset does not certify new prompts. Do not create a false review receipt. Dataset and scripts are fingerprinted at registration.
2. Exact pinned native weights; original Tiny Aya cached BF16 model can run FP32 when sufficient RAM remains after E1/E2 jobs; historical FP32 model weights require ~13.4GB plus activations. Qwen3-4B native weights are being pursued separately; quantized GGUF is not an exact native source substitute. Any model/language qualification must be shown separately.
3. Real-model parity gates (identity, empty mask, teacher full replay, native cached/score and gradient audit) before interpreting optimized backend. If native gates fail, register a separately labeled direct run or report exclusions.
4. Actual reviewed development calibration, sealed mask policy, prospective held-out executions, raw transcripts, family-level and seed-specific metrics. Scientific selective-control verdict remains open.

## Files
PROTOCOL.md; README.md; prepare_pairs.py; prospective_core.py; run_exp4.py; shared_prefix_gradient.py; check_shared_prefix_engineering.py; test_prospective.py; engineering_fixture; Aya_extended_preflight; Qwen3_17_extended_PROXY; SELECTED_NEUTRAL_REVIEW_CANDIDATES.csv; punctuation_supplement_DRAFT.json; neutral_punctuation_supplement.py; aya_old_pair_engineering/events.jsonl.


Latest final optimized engineering run (same-cut sensitivity, shared native candidate capture and shared score gradient, strict neutral recipient/donor baselines) passed all 84/84 fixture rows, with sealed policy and summary. Still random-weight synthetic engineering only; no new scientific result.
