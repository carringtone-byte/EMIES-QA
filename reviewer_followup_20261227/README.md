# Four follow-up experiments: reproducibility evidence

This supplement preserves the evidence from the bounded follow-up study (27–28 December 2026). It adds **140,496 behavioural generations** across Experiments 1 and 2, plus separate native/quantized mechanistic measurements and prospective intervention diagnostics. All five decoding seeds (17, 29, 43, 71, 101) and greedy runs are retained; seeds are not independent scenario families.

| Experiment | Evidence and implementation | Principal finding |
| --- | --- | --- |
| 1. Field-name interference | [Report](exp1/EXPERIMENT1_REPORT.md), [cross-model results](exp1/CROSS_MODEL_FINDINGS.md), [whitespace crossover](exp1/WHITESPACE_FINDING.md), [raw decks and code](exp1/), [paired and individual-seed tables](exp1/analysis/) | 34,416 outputs. Original effects reproduce, but boundary whitespace explains substantial variation. Matched contrasts are smaller and model-dependent. |
| 2. Independent families | [Preregistration](exp2/PREREGISTRATION.md), [bounded protocol](exp2/TIME_BUDGET_AMENDMENT.md), [datasets and score code](exp2/), [family-level reports](exp2/english_only/reports_parent_only/) | 106,080 outputs, 20 families; Qwen English ledger contrast −16.67 pp (family CI −25.00 to −9.17). Kiswahili draft −1.67 pp, with failed qualifications. |
| 3. Mechanistic investigation | [Runtime gate](exp3/native_direct_diagnostic/fp16_behavior_gate_diagnostic.json), [reciprocal traces](exp3/native_direct_diagnostic/direct.jsonl), [signed/local/norm/random diagnostic](exp3/native_additive_rank_diagnostic/), [native code](exp3/), [failed GGUF controls](exp3/gguf_diag/) | Native/quantized agreement gate failed; separately labelled within-FP16 diagnostics include 96 reciprocal patch records. Candidate-specific additive score changes do not establish answer recovery. |
| 4. Prospective attribution | [Frozen protocol](exp4/BUDGET_PILOT_PROTOCOL.md), [English pilot](exp4/Qwen4_EN_12h_additive_diagnostic/), [Kiswahili pilot](exp4/Qwen4_SW_12h_additive_diagnostic/), [English screen](exp4/Qwen4_EN_screened_extension/), [Kiswahili screen](exp4/Qwen4_SW_screened_extension/), [code and failed controls](exp4/) | 56 measured selector/seed rows. No strict eligible pair among 60 screened pairs: selective recovery rate is undefined, not 0%. |

## Offline checks

From the repository root (Python 3.11+):

```sh
python reviewer_followup_20261227/verify_release.py
python reviewer_followup_20261227/exp1/verify_exp1.py
python reviewer_followup_20261227/exp2/verify_budget_reports.py
python reviewer_followup_20261227/exp2/verify_budget_reports.py --report-complete
python reviewer_followup_20261227/exp2/verify_budget_reports.py --sw-report
python reviewer_followup_20261227/exp4/test_prospective.py
python -m unittest discover -s tests
```

The first command is read-only (byte-level integrity and counts). E1 independently joins prompt IDs, verifies rendered hashes and rescores raw answers; E2 verifies frozen decks and streams; the two report commands regenerate family/seed analyses and write local result files. E4 unit tests check prospective logic and are not model reruns. E1 analysis and whitespace scripts regenerate the supplied summary CSVs. Run report regeneration in a disposable checkout to retain exact archival files.

## Live replay

The exact weights/build/decoding settings are recorded in runtime JSON records. The historical Windows launchers and engineering scripts are preserved for transparency; they contain example local paths that must be rebased and historical time limits that must be set anew. E1 uses pinned llama.cpp build 12602, commit 418fe97b5 and the three recorded GGUF hashes. E2 English and authorized draft Kiswahili tranches have separate freeze manifests. E3/E4 use native Qwen3-4B with original runtime settings and candidate scoring; see their protocol locks and failed-control records. Do not bypass the review or alignment gates. No model weights or executables are distributed. The earlier standalone Colab notebook remains the lightweight example for the original study; it does not execute these full follow-up experiments.

## Scope, provenance and anonymity

The new Kiswahili prompts were authorized for draft inference but **not human linguistically validated**. Earlier original prompt validation does not cover the new families. The full original E3/E4 plans were not completed: bounded, transparently labelled diagnostics and exclusions are retained alongside unsuccessful attempts. The work does not warrant pooling across runtimes or treating score reconstruction as selective answer recovery.

[Source provenance](SOURCE_PROVENANCE.json) records original archive and member hashes, published member hashes, metadata sanitization and omissions. Original frozen prompts and raw model responses are unchanged. Historical logs, protocols and lock manifests may reference original filenames or pre-redaction code hashes. Identifying institutional/user names and local paths were sanitized in non-scientific metadata and historical scripts; redundant verbose HTTP server logs, manuscript/figure PDFs, and the opaque nested fixture ZIP were excluded (PNG figures and expanded fixture files are included). No manuscript PDF or manuscript source is included. File hashes in the release provenance are for this public supplement; historical manifests remain as evidence of the original locks. Reviewer-facing copies may additionally redact identifying strings/links according to the mirror service.
