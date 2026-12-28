# Evaluation and Mechanistic Interpretability of Evidence Scope in English and Kiswahili Question Answering

[![Release](results/figures/badge_release.png)](CHANGELOG.md) [![Offline verification](results/figures/badge_verification.png)](docs/REPRODUCING.md)

This repository contains synthetic evidence-scope question-answering experiments in English and Kiswahili, covering ten model checkpoints, five decoding seeds, reciprocal activation patching and signed attribution. We study how instruction wording changes the use of explicitly recorded evidence. No patient records or clinical safety evaluations are included.

[Results index](results/README.md) · [Reproduction guide](docs/REPRODUCING.md) · [Standalone notebook](notebooks/evidence_scope_demo.ipynb) · [Extended experiments](extended_experiments/README.md) · [Data dictionary](data/README.md)

## Overview

The original constrained panel comprises 904 prompts per checkpoint and 54,240 generations (greedy plus five sampling seeds). Three checkpoints passed the language-specific qualification gates in both languages. All results, including failed qualification and unequal-token exclusions, are retained.

![Qwen3-4B original ledger accuracy in English and Kiswahili](results/figures/ledger_accuracy.png)

*Figure 1. Original neutral-scope prompt contrast; 24 worlds per condition. The follow-up whitespace crossover below shows why this contrast cannot be attributed solely to field-name repetition.*

| Checkpoint | English (greedy, no cue → mention) | Kiswahili (greedy, no cue → mention) | Kiswahili change, five seeds (mean ± SD) |
|---|---:|---:|---:|
| Qwen3-4B | 6/24 → 1/24 | 17/24 → 0/24 | −70.8 ± 2.9 pp |
| Tiny Aya Global | See panel | See panel | −9.2 ± 3.5 pp |
| AfriqueQwen | See panel | See panel | +7.5 ± 5.4 pp |

Sources: [full model/language panel](results/primary_panel.csv), [individual decoding seeds](results/decoding_individual_seeds.csv), [seed-by-arm counts](results/decoding_seed_arm_counts.csv).

The signed patch-space path estimate had lower mean absolute error than local gradients or activation norms on four held-out English pairs for Qwen2.5-0.5B (0.044, 0.158 and 0.099). It ranked first in two of seven measured held-out native strata. See [native patching results](results/native_patching_rescore.json) and [other mechanistic probes](results/additional_patching_rescore.json).

## Extended experiments

| Experiment | Principal result | Evidence |
|---|---|---|
| Field-name interference | 34,416 generations; separator whitespace materially changes the original Qwen3-4B Kiswahili effect. Wording effects remain after selected controls. | [E1 report](extended_experiments/exp1/EXPERIMENT1_REPORT.md), [whitespace crossover](extended_experiments/exp1/WHITESPACE_FINDING.md) |
| Independent scenario families | 106,080 generations in 20 new families; English Qwen3-4B ledger contrast −16.67 pp (family CI −25.00 to −9.17). Draft Kiswahili −1.67 pp with qualification failures. | [E2 family results](extended_experiments/exp2/english_only/reports_parent_only/) |
| Native mechanistic diagnostics | Native/quantized agreement gate failed; 96 reciprocal patch records from separately labelled FP16 diagnostics. | [E3 gate](extended_experiments/exp3/native_direct_diagnostic/fp16_behavior_gate_diagnostic.json), [patch records](extended_experiments/exp3/native_direct_diagnostic/direct.jsonl) |
| Prospective attribution | 56 selector/seed pilot rows; no strictly eligible pair among 60 screened pairs. Selective recovery rate is undefined. | [E4 protocol](extended_experiments/exp4/BUDGET_PILOT_PROTOCOL.md), [English screen](extended_experiments/exp4/Qwen4_EN_screened_extension/summary.json), [Kiswahili screen](extended_experiments/exp4/Qwen4_SW_screened_extension/summary.json) |

![Qwen3-4B Kiswahili whitespace crossover](results/figures/whitespace_crossover.png)

*Figure 2. E1 greedy ledger accuracy under single/double separator spaces. Each bar uses 24 worlds. The whitespace intervention changes tokenization as well as spacing.*

[Full extended evidence and verification](extended_experiments/README.md) · [All figures and captions](results/figures/README.md)

## Reproduce

Run the archived analyses with Python 3.11+; no model weights, GPU or additional dependencies are needed.

~~~sh
python reproduce.py --output runs/archived_scores.json
python audit_native_patching.py
python audit_additional_patching.py
python -m unittest discover -s tests
python extended_experiments/verify_release.py
~~~

These commands independently rescore archived outputs and validate frozen evidence. They do not perform fresh inference.

For fresh inference, use the [standalone notebook](notebooks/evidence_scope_demo.ipynb). On GitHub, use [Open in Colab](https://colab.research.google.com/github/carringtone-byte/EMIES-QA/blob/main/notebooks/evidence_scope_demo.ipynb). The notebook embeds the 904 prompts, archived completions, scoring and intervention code; no auxiliary uploads or API keys are needed. Anonymous reviewers can download only the notebook and open it in Colab, or use Jupyter locally. It automatically fetches the pinned model weights/runtime when live cells are enabled. CPU runs a reduced mechanistic demonstration; a GPU is recommended for the full eight-node scan. See the [reproduction guide](docs/REPRODUCING.md) for the CLI, hashes and model requirements.

## Repository structure

| Location | Contents |
|---|---|
| [data](data/README.md) | Joined prompt-response transcripts and schemas |
| [results](results/README.md) | Result index, seed tables, native score audits and figures |
| [notebooks](notebooks/README.md) | Standalone evaluation and mechanistic demonstration |
| [extended_experiments](extended_experiments/README.md) | Four extensions, frozen decks, full answers, controls and analysis |
| [archive](archive/) | Original raw evidence, historical protocols and implementation |
| [validation](validation/) | Cross-backend verification and human-review instrument |
| [docs](docs/README.md) | Reproduction, scope, provenance, checkpoint registry and licensing |

## Scope and citation

Two Haki marketing staff members completed internal human validation of the **original** Kiswahili prompts after the frozen experiments. No reviewer-level agreement records are supplied. The new Kiswahili cues and families in the extended experiments were authorized for draft inference but not human linguistically validated.

Five decoding seeds measure sampling sensitivity, not independent training runs. Family-level inference uses scenario families, not prompts or seeds, as independent units. Quantized behavioral and native mechanistic results are reported separately. The diagnostic controls and negative findings remain part of the release.

Use the versioned [artifact citation](docs/CITATION.md) and [release history](CHANGELOG.md). See [license status](docs/LICENSE_STATUS.md) for upstream model terms and the current repository licensing status.
