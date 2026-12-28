# Time-bounded E2 amendment (Dec 27, 2026; outcome-blind)

The user's new 12-hour budget for remaining E2-E4 work ends 11:35 EAT on Dec 28. The currently running all-arm 20-family English panel (86,040 generations) remains unchanged. This reduced Kiswahili option is supplementary and cannot be started or frozen without actual human linguistic review of the exact new draft artifacts. Previous internal review of the original four families is not approval of these 20 families.

## Kiswahili Qwen-only study, conditional on genuine signoff

Preserve all 20 families, all six counterbalanced worlds per family, the original official/report scopes and original no-cue, mention-only and lookup conditions. Reserve all five qualification controls per family and all five decoding seeds 17, 29, 43, 71, 101 plus greedy. Keep neutral paraphrase and the selected existing numeric/generic-label contrast in the neutral scope. The prior archive fallback_controls.json selected this contrast before any new outcomes (E1 Qwen Kiswahili family-macro effect -37.5 pp, all four old families, rank of predeclared eligible comparisons). No new family or checkpoint outcomes inform this choice. All original reviewed prompt rows are preserved byte-for-byte; no whitespace or wording changes. This omits other new SW variants and SW runs of Aya and Afrique; no full bilingual panel claim.

Fixed primary: scope-0 ledger mention-only minus no-cue, greedy Qwen3-4B, across the six worlds in each of 20 families. The five seed repetitions give separate sampling sensitivity. Qualification: 90/100 pooled and at least 15/20 each category, per language per mode. English qualification must also pass for bilingual claims. Secondary official, separate fact, joint correctness, original scope/lookup, paraphrase and matched field controls are included in the deterministic stopping hierarchy below. The original exact family-level sign-flip and 20,000 resample percentile CI, all per-family outcomes and answer-error source counts are retained; no confirmatory interval/test until all 20 paired six-world contrasts are observed. Do not substitute a smaller family subset or treat seeds as independent families.

| Fixed tier | Prompts | Generations incl 6 modes | Cumulative generations |
|---|---:|---:|---:|
| 0: 5 qualification probes per family | 100 | 600 | 600 |
| 1: scope-0 ledger, mention/no cue | 240 | 1,440 | 2,040 |
| 2: scope-0 official/separate, mention/no cue/joint | 480 | 2,880 | 4,920 |
| 3: scope-0 directed lookup, all tasks | 360 | 2,160 | 7,080 |
| 4: scope-1 all original arms and tasks | 1,080 | 6,480 | 13,560 |
| 5: scope-0 neutral paraphrase, all tasks | 360 | 2,160 | 15,720 |
| 6: scope-0 matched numeric-present/generic-label, all tasks | 720 | 4,320 | 20,040 |

At recent English Qwen throughput near 8.5-8.8 generations/s, the aggregate estimate is around 38-40 minutes; slower SW tokenisation/model behaviour could change this, so the first 2,040 generations (primary plus qualification) are prioritised. Stop starting completions 5 s before the earlier of 60 minutes after launch and 04:15 EAT Dec 28; exact interrupted prefix is saved. Time caps, not observed errors/accuracy, decide whether higher tiers execute. A runtime failure also stops and records the reason; resume only if exclusive GPU and the original absolute deadline remain.

## Execution

1. Current English-only run is not modified. Metadata-only verification: python verify_budget_reports.py. This verifies each observed complete line is the expected frozen prompt/seed/model in exact job order, render SHA, exact Qwen chat template and same-model repeated tokenisation, weight version and flags against E1. It does not print or inspect raw-answer fields. The complete stream SHA and count are emitted after completion. Aya/Afrique content inclusion and hash integrity are checked; not independently re-tokenised.
2. If the exact new Kiswahili artifact genuinely receives documented signoff, create the completed review JSON with original review format, all family approvals true and exact three original artifact digests; retain human source/reviewer/date. Do not fill these fields from assistant judgment. Then python sw_budget.py --freeze REAL_SIGNOFF.json. Use python sw_budget.py --plan before review to read only counts; this creates no freeze.
3. Only after English GPU released and parent confirms exclusive handoff: python -u sw_budget.py --run --gpu-handoff-confirmed --max-minutes 60 --deadline 2026-12-28T04:15:00+03:00. Compile-time absolute cutoff also prevents extension. The cached Qwen weight and server hashes must match the verified English Qwen runtime. No additional downloads, GPU concurrency, or outcome-dependent arm selection. Exact prompts/raw answers/seeds, runtime, tier counts and end status persist in sw_qwen_budget/runs. If signing is not real, late, or there is insufficient E2 window, stop this conditional SW tranche, report original SW primary not evaluated.
4. Parent-only English per-complete-model report: python verify_budget_reports.py --models Qwen3-4B --report-complete (or other checkpoint; all models is default). The report verifies complete provenance before scoring, writes english_only/reports_parent_only/<model>/REPORT.md, scores.json, family.csv. This operation reads outcomes and must stay out of the E4 selectors' context. For partial SW after successful freeze/run and complete EN Qwen, python verify_budget_reports.py --sw-report produces a model-specific joined EN/full-reduced-SW result with bilingual qualification gates and partial secondary cells explicitly indicated.
5. E4 selectors must never be shown E2 held-out raw responses, family-specific scores, error-source/contrast tables, any report contents, or held-out intervention/full-swap results before frozen mask selection. They may use static deck metadata, fixed development/held-out assignments, and outcome-blind stream counts. E2 analysis by root is separate; E4 selector tasks do not need access to these folders. Donor prompt IDs are entirely excluded from this E2 inference.

Tests: python sw_budget.py --self-test verifies exact tier counts, all families/counterbalances, no donor rows, time-zone cutoff, and refuses the unsigned template with no freeze. python verify_budget_reports.py --self-test checks six-mode metadata-only fixture, malformed prefix rejection, and partial trailing line handling. These fixtures and planning do not generate model answers. Actual SW inference is blocked by missing signoff; engine/time cap on real reviewed SW prompts is unverified. English live provenance check is allowed, without answer scoring.




## Recorded owner waiver, 23:41 EAT — amendment supersedes review-only execution gate

Project owner's exact message at 23:41:17 EAT on Dec 27 ([private message identifier withheld]) was: "proceed with the kiswahili prompts you have my permission". This authorizes use of the current exact new draft without linguistic signoff; it does not state that human validation occurred. Accordingly the separate owner-authorization certificate OWNER_AUTHORIZED_SW_DRAFT_UNVALIDATED.json pins the exact three existing artifact digests and exact owner message. It expressly sets confirmed_human_review=false. The current new dataset must remain labeled unvalidated; SW behavioral contrasts are exploratory, including the previously prespecified primary contrast. Qualification controls measure model task performance, not prompt-language validity. There are no fabricated family-level review approvals or reviewers.

The reduced budget deck has now been frozen under status OWNER_AUTHORIZED_DRAFT_UNVALIDATED: 3,340 exact unchanged SW rows, SHA-256 b6c14e0f1228e54c14e2f0001e2514c3e4d4695eb94bf0574885db2f345ad660. The freeze is in sw_qwen_budget. No SW model inference has been started. The original English results and launcher remain untouched. Once E2 EN GPU is released, run:

    python -u sw_budget.py --run --gpu-handoff-confirmed --max-minutes 60 --deadline 2026-12-28T04:15:00+03:00

After the tranche finishes or times out, parent-only scoring:

    python verify_budget_reports.py --sw-report

This writes english_only/reports_parent_only/qwen_combined_sw_DRAFT_UNVALIDATED/ with bilingual qualification intentionally null, per-language performance-control results, and exploratory family-level contrasts. Pairwise p/CI are omitted for incomplete family coverage; complete SW-family p/CI are descriptive within the unvalidated authored deck, not confirmatory cross-language claims.

Future independently human-reviewed exact artifact signoff may be frozen using python sw_budget.py --freeze REAL_SIGNOFF.json, but stores a separate sw_qwen_budget_reviewed/ freeze and does not relabel previously measured draft results. Any new reviewed run requires --reviewed-run, actual signoff and separate authorization outside this expired compute window. --sw-reviewed-report handles that separate stream only.
