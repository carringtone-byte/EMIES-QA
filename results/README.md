# Results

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
