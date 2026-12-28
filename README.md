# EMIES-QA: Evaluation and Mechanistic Interpretability of Evidence Scope in English and Kiswahili Question Answering

**Research reproduction package | ACME Paper III | v0.1 research release**

Does naming an unrelated field change which explicitly recorded fact a model will answer? We test controlled synthetic record-question pairs across ten English/Kiswahili-capable checkpoints, and trace complete-answer score changes using reciprocal activation patching and a modified signed attention rollout. No real patient records or clinical safety claims are involved.

[Open in Colab](https://colab.research.google.com/github/carringtone-byte/EMIES-QA/blob/main/notebooks/ACME_Paper_III_Standalone_Colab.ipynb) | [Notebook](notebooks/ACME_Paper_III_Standalone_Colab.ipynb) | [Data dictionary](data/README.md) | [All results](results/README.md) | [Reproduction guide](docs/REPRODUCING.md)

> **Language review update (27 December 2026):** Two Haki marketing staff members completed human validation of the Kiswahili prompts. This is internal human validation, not a claim of independent external bilingual adjudication. Individual review forms and agreement statistics are not included. The original frozen data/output records are unchanged; historical protocol and manuscript notes reflect their status at execution.

## Four follow-up experiments (28 December 2026)

The [follow-up reproducibility supplement](reviewer_followup_20261227/README.md) contains the frozen decks, raw model answers, all five decoding seed records, family-level results, native interventions and unsuccessful controls, prospective masks and held-out screening for the four new experiments. See its evidence map, limitations and offline verification commands. The original results below are historical references, not pooled with these runs.

## Main results

![Paired field-name contrast for Qwen3-4B in English and Kiswahili](results/primary_effect.svg)

| Checkpoint / contrast | English | Kiswahili |
|---|---:|---:|
| Qwen3-4B, greedy ledger accuracy, no cue → mention | 6/24 → 1/24 | 17/24 → 0/24 |
| Qwen3-4B, five-decoding-seed mean change ± sample SD | See panel CSV | −70.8 ± 2.9 pp |
| Tiny Aya Global, five-decoding-seed change | See panel CSV | −9.2 ± 3.5 pp |
| AfriqueQwen, five-decoding-seed change | See panel CSV | +7.5 ± 5.4 pp |

The constrained panel has 904 prompts per checkpoint (432 core and 20 controls per language), greedy plus five sampling settings: **54,240 generation rows**. Qualification is at least 18/20 controls and at least 3/4 per control category, separately by language. A failed gate is retained, not interpreted as a null effect. Repeated seeds measure decoding variation, not independently trained models.

For Qwen2.5-0.5B, the signed patch-space path method reproduced complete-answer score changes more closely than local gradient and activation norm on four held-out English pairs (MAE 0.044, 0.158 and 0.099 respectively). It was best on only two of seven measured held-out strata in the six-checkpoint native grid. This is score fidelity, not evidence of selective answer repair or a language-general mechanism. The separate quantized first-token margin audit is not pooled with native intervention results.

[Machine-readable individual seed tables](results/README.md#individual-seeds) include every decoder seed, seed-by-arm outcome, all true-label and label-permuted external readout fits, and exact paired counts and qualification.

## Quick start (no model, GPU or packages)

Python 3.11+:

```sh
python reproduce.py --output runs/archived_scores.json
python audit_native_patching.py
python audit_additional_patching.py
python -m unittest discover -s tests
python run_demo.py archived
```

The commands independently recalculate from raw generated text/termination codes and patch measurements, checking evidence hashes, exact prompt joins and saved results. They do not re-run the underlying model.

## Live experiment (small informative Qwen2.5-0.5B)

Open the [self-contained notebook](notebooks/ACME_Paper_III_Standalone_Colab.ipynb) in Google Colab and Run all. No uploads, API keys, repository clone or external data files are required: the frozen 904 prompts, archived 904 Qwen0.5B replies, ten-checkpoint results and patch code are embedded. Downloads use publisher weights and pinned runtime identifiers. The default behavioral sample is 136 prespecified rows; `FULL_PANEL=True` runs 904. Native patching automatically uses the reduced one-node check on CPU or full eight-node scan on GPU (`NATIVE_BUDGET` overrides). CPU-only full native evaluation is slow.

Or run the command line on your own machine (provide pinned llama.cpp b12602/418fe97b5, exact GGUF; see [guide](docs/REPRODUCING.md)):

```sh
python run_demo.py behavior --weights models/Qwen2.5-0.5B-Instruct-Q4_K_M.gguf --server llama-server --output runs/behavior
python run_demo.py native --native-model models/qwen05 --output runs/native --device auto
```

The launcher does not download weights without `--download`. Native checkpoint is ~1 GB, GGUF ~491 MB; no weights are distributed. CPU and GPU/runtime variants are separate experimental conditions.

## Repository layout

| Directory/file | Purpose |
|---|---|
| [data/](data/) | Joined prompt/response transcripts plus schema |
| [results/](results/) | Full rescored tables, compact panel CSV, patch and readout summaries |
| [notebooks/](notebooks/) | Standalone Colab example |
| `reproduce.py`, `audit_*`, `refit_heads.py`, `run_demo.py` | Portable scorer, patch auditors, optional external readouts, fresh sample launcher |
| [archive/](archive/) | Canonical raw rows, frozen decks, protocols, scores, activation traces, features and historical implementation |
| [validation/](validation/) | Fresh cross-backend behavioral checks, reduced native smoke check, blank bilingual review instrument |
| [docs/](docs/) | Artifact map, provenance, model registry, scope and release status |

The original unredacted research archive and manuscript files remain private. This public repository contains deduplicated extracted evidence and unique scientific supplemental files, with a byte manifest for distributed contents. See [provenance](docs/PUBLIC_PROVENANCE.json) and the [artifact map](docs/ARTIFACT_MAP.md).

## Verification and limits

- All ten checkpoints' archived output scores and native/quantized audit results match the original scientific results; original model weights and train/test splits are frozen.
- Fresh Windows Vulkan sample (27 December): exact weight/build, 136/136 text-and-stop matches, 136/136 prompt hashes. Fresh Linux CPU sample: 125/136 text-and-stop matches; English ledger effect agrees, Kiswahili model fails controls in both. These are portability checks, not extra authored independent scenarios.
- Reduced pinned native CPU smoke: identity and teacher-forced full-swap errors 0, endpoint parity with archived pair within 4.27e−6. One-node closure is deliberately coarse, and the full eight-node standalone rerun remains unverified on GPU.
- The internal human validation does not establish semantic equivalence across arbitrary paraphrases, a population language effect, clinical competence, or generalizable internal mechanism. Unequal-token pairs are excluded rather than imputed. External readout fits are English-only.

## Citation and licensing

This is a research reproduction repository. Manuscript PDFs and manuscript sources are intentionally withheld. No blanket license is granted at this stage; see [license status and upstream notices](docs/LICENSE_STATUS.md). The final paper citation and author metadata will be supplied separately. The repository includes no model weights or upstream executable code. Cite the repository URL and commit or release identifier when referring to these artifacts.
