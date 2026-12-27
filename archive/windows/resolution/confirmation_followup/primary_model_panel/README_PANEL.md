# Paper III main model panel

Primary model analysis uses the identical 904-row English/Kiswahili prompt-body deck from the previous qualified follow-up, across all available historically investigated checkpoints. It is a fixed-panel follow-up, not a model population estimate or an independent language-validity assessment. Afrique and Tiny Aya are primary models. Distinguish a model that ran from a model/language that qualified. Do not replace low scores or failed gates after looking at them.

## Entry points
- `python -u run_primary_model_panel.py primary MODEL...` runs or resumes greedy output, exactly row-aligned. Numeric format and all counts (including failure categories) are retained.
- `python -u run_primary_model_panel.py samples MODEL...` runs or resumes five stochastic seed settings at temp 0.35 in the same digit grammar. These describe sampling, not trained model variability.
- `python -u fit_model_panel_heads.py MODEL...` fits genuinely independent initialized rank-four readouts across five seeds on frozen model features with the old English train-family/holdout-family split. This is an auxiliary analysis, not independent pretraining, model adapter training, or a Kiswahili effect.
- Keep one Windows GPU runner (port 18821) at a time. Check row counts and server state before launching another. Single-cell entry points are resumable. The Windows Africa file is the previously cached Instruct-v2 Q5_K_M checkpoint. Its precision differs from most GGUF rows. Aya is publisher Q4_K_M; log exact revision and file digest.
- KW5/MORENA and optionally Crane run on separate Cloud under models/. Their native CPU precision and tokenizer differ; report backend/quantization per checkpoint, don't imply controls isolate model architecture. Comparing deterministic seed results as independent trials is wrong. Cluster by authored scenario before any generalization, with only four scenarios report finite-deck exact counts and paired gains/losses.
- Main test: neutral-scope field mention vs no cue on ledger, by language and checkpoint. Earlier result is same locked deck and not an independent authored replication. Report all six arms for official, ledger, fact and joint. Failed qualification is itself documented, not affirmative or negative evidence of the wording effect.
- Existing manuscript version PDF: [private source reference omitted]; .tex: [private source reference omitted]. Do not revise claims without fully checking data. Independent Kiswahili validation remains pending, 

