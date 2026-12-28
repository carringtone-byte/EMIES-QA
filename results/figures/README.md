# Figures

The following figures are generated directly from the archived numerical records. PNG versions are 300 dpi and suitable for rendering in anonymous repository browsers; SVG versions are vector exports. Original archived figures are preserved separately.

| Figure | PNG | SVG | Evidence and interpretation |
|---|---|---|---|
| 1. Original ledger accuracy | [PNG](ledger_accuracy.png) | [SVG](ledger_accuracy.svg) | [Primary panel](../primary_panel.csv); Qwen3-4B greedy counts, 24 worlds per condition. The historical comparison confounds separator spacing. |
| 2. Whitespace crossover | [PNG](whitespace_crossover.png) | [SVG](whitespace_crossover.svg) | [Whitespace cells](../../extended_experiments/exp1/analysis/whitespace_cells.csv); changes to separator spaces also change token count/position. |
| 3. Field-label conditions | [PNG](field_label_accuracy.png) | [SVG](field_label_accuracy.svg) | [E1 seed cells](../../extended_experiments/exp1/analysis/seed_cells.csv); greedy results, all six model-language strata, 24 worlds per cell. |
| 4. Family effects | [PNG](family_effects.png) | [SVG](family_effects.svg) | [E2 family data](../../extended_experiments/exp2/english_only/reports_parent_only/Qwen3-4B/family.csv); 20 English families, greedy neutral-scope mention minus no cue. Dashed line is the family mean, not a CI. |
| 5. Native patch diagnostics | [PNG](native_patch_diagnostics.png) | [SVG](native_patch_diagnostics.svg) | [E3 reciprocal records](../../extended_experiments/exp3/native_direct_diagnostic/direct.jsonl); average absolute change over the two directions at each residual cut. These are two within-FP16 diagnostic pairs following the failed cross-runtime gate, not population or answer-recovery estimates. |

Regenerate with Python, NumPy and Matplotlib:

~~~sh
python scripts/render_figures.py
~~~
