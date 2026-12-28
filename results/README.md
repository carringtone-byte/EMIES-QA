# Results and evidence index

Each row links the reported result to the numerical evidence and the relevant reproduction entry point. All archived data and raw responses are retained, including unsuccessful runs.

| Result | Table / raw evidence | Analysis / figure |
|---|---|---|
| Original paired ledger contrast | [20 model-language rows](primary_panel.csv), [five seeds](decoding_individual_seeds.csv), [arm counts](decoding_seed_arm_counts.csv) | [Figure 1](figures/ledger_accuracy.png), [scorer](../reproduce.py), [seed export](../export_seed_results.py) |
| Question and response correctness | [Joined transcripts](../data/transcripts.jsonl.gz), [all assay scores](reproduced_scores.json) | [scorer](../reproduce.py) |
| External readout and permutation controls | [100 fits](readout_individual_seeds.csv), [refit comparison](refit_verification.txt) | [readout code](../refit_heads.py) |
| Native reciprocal patching and score fidelity | [native rescore](native_patching_rescore.json), [other probes](additional_patching_rescore.json), [matched-native transcript archive](../data/matched_native_transcripts.jsonl.gz) | [native audit](../audit_native_patching.py), [additional audit](../audit_additional_patching.py), [notebook](../notebooks/evidence_scope_demo.ipynb) |
| E1: field-label substitutions | [paired contrasts](../extended_experiments/exp1/analysis/paired_contrasts.csv), [seed cells](../extended_experiments/exp1/analysis/seed_cells.csv), [source errors](../extended_experiments/exp1/analysis/error_sources.csv) | [E1 analysis](../extended_experiments/exp1/analyze_exp1.py), [Figure 3](figures/field_label_accuracy.png) |
| E1: whitespace crossover | [whitespace cells](../extended_experiments/exp1/analysis/whitespace_cells.csv), [paired results](../extended_experiments/exp1/analysis/whitespace_paired.csv) | [whitespace analysis](../extended_experiments/exp1/analyze_whitespace.py), [Figure 2](figures/whitespace_crossover.png) |
| E2: generalisation | [English family results](../extended_experiments/exp2/english_only/reports_parent_only/Qwen3-4B/family.csv), [draft Kiswahili](../extended_experiments/exp2/english_only/reports_parent_only/qwen_combined_sw_DRAFT_UNVALIDATED/REPORT.md) | [verification and report code](../extended_experiments/exp2/verify_budget_reports.py), [Figure 4](figures/family_effects.png) |
| E3: native diagnostics | [failed runtime gate](../extended_experiments/exp3/native_direct_diagnostic/fp16_behavior_gate_diagnostic.json), [reciprocal records](../extended_experiments/exp3/native_direct_diagnostic/direct.jsonl) | [native directory](../extended_experiments/exp3/), [Figure 5](figures/native_patch_diagnostics.png) |
| E4: prospective attribution | [English pilot](../extended_experiments/exp4/Qwen4_EN_12h_additive_diagnostic/summary.json), [Kiswahili pilot](../extended_experiments/exp4/Qwen4_SW_12h_additive_diagnostic/summary.json), [English screen](../extended_experiments/exp4/Qwen4_EN_screened_extension/summary.json), [Kiswahili screen](../extended_experiments/exp4/Qwen4_SW_screened_extension/summary.json) | [frozen protocol](../extended_experiments/exp4/BUDGET_PILOT_PROTOCOL.md), [selector tests](../extended_experiments/exp4/test_prospective.py) |

[Figure gallery and captions](figures/README.md)

## Original result files


- [`primary_panel.csv`](primary_panel.csv) is a tidy, 20-row model/language view of the primary neutral-scope ledger mention contrast. All counts are out of the stated denominator; nonqualified rows remain visible. Seed mean and sample SD are over five decoder runs, not five trained replicas.
- [`reproduced_scores.json`](reproduced_scores.json) reproduces every behavioral assay from raw outputs. `validated_archive_files` counts the candidate's manifest, not the original private archive. All scientific fields are unchanged.
- [`native_patching_rescore.json`](native_patching_rescore.json): six native grids, 96 adjudicated pairs, 58 measured and 38 unequal-length exclusions. Family macro reciprocal absolute error in complete-answer score units, not accuracy.
- [`additional_patching_rescore.json`](additional_patching_rescore.json): Tiny Aya common-mask and two distinct 4B quantized generation probes; do not pool with six-grid native results.
- [`refit_verification.txt`](refit_verification.txt): 100 archived external head parameter readbacks; 80 Windows refits bitwise-identical, 20 native cloud refits of which 16/20 match predictions, none bitwise.
- [`primary_effect.svg`](primary_effect.svg): descriptive Qwen3-4B paired ledger accuracy, fixed denominator 24 per arm. No confidence intervals purporting independent prompts.

All are archived reanalysis unless explicitly marked fresh validation. See [validation evidence](../validation/) for new backend checks.
## Individual seeds

- [`decoding_individual_seeds.csv`](decoding_individual_seeds.csv): 100 rows (all ten checkpoints, both languages, five prespecified seeds), exact no-cue/mention counts, paired gains/losses and change for official, ledger and separate facts, qualification category counts and formatting failures.
- [`decoding_seed_arm_counts.csv`](decoding_seed_arm_counts.csv): 600 rows, all six arms, official/ledger/separate/joint correct out of 24 worlds.
- [`readout_individual_seeds.csv`](readout_individual_seeds.csv): 100 true-label and label-permuted readout fits, with per-task train/held-out counts. Held-out counts are checked directly against archived predictions and held-out labels.
- `python export_seed_results.py` reconstructs these tables from raw archived output scores and readout records; the manuscript PDFs and source are deliberately not distributed here.
