# Experiment 4 follow-up

This folder is private experimental work. No changes to research repository or the pinned anonymous reviewer snapshot.

## Status
The prospective analysis code is ready. New family prompts and longer neutral substitutions remain **draft until actual human Kiswahili review**. Tokenizer-only alignment is not inference and does not establish generalization or causal recovery.

### Data paths
- ../exp2/draft_deck.jsonl, donor_deck.jsonl, neutral_candidates.jsonl, neutral_extended_candidates.jsonl.
- prepare_pairs.py: exact local tokenizer-only structural preflight. All attempts saved; first eligible value-disjoint pair per family and language, in counterbalanced ordering, is the default independent-family battery.
- Aya_tokenizer_preflight / Aya_extended_preflight: actual cached Tiny Aya tokenizer (no model inference).
- Qwen3_17_tokenizer_PROXY / Qwen3_17_extended_PROXY: Qwen3-1.7B tokenization-only proxy; exact 4B tokenizer verification must be separate. Never call this Qwen3-4B native evidence.
- SELECTED_NEUTRAL_REVIEW_CANDIDATES.csv: requested review supplement. Human approval must cover exactly the selected longer cue, not merely other alternatives.

### Scientific run commands (after documented review)
Python 3.10+, locally installed torch and transformers. Use a pinned/native checkpoint already present; no downloads. The launcher checks and records every native weight hash.

    python prepare_pairs.py --source ../exp2 --tokenizer /path/to/native-checkpoint --output tokenizer_preflight --extended

Create a review receipt for the exact derived pair deck only after actual reviewer confirmation:

    {"status":"human_review_complete","dataset_sha256":"<sha256 of pair_deck.json>","source_review":"<actual signed/reported review record; do not fabricate>","neutral_review":"<actual confirmation for exact substituted variants>"}

Hashes bind specific reviewed source and matched transformations. Do not create a receipt using inferred or machine-translated feedback. Main paper's historical human review does not automatically certify these new families. A draft engineering pilot is marked and stored separately and must not appear in scientific results.

    python run_exp4.py register --run-dir Aya_confirmed --dataset tokenizer_preflight/pair_deck.json --review-record review_receipt.json --model TinyAyaGlobal --model-path /path/to/tiny-aya-global --device cpu --dtype float32 --threads 4 --candidate-batch 1 --score-backend shared --capture-backend shared
    python run_exp4.py calibrate --run-dir Aya_confirmed
    python run_exp4.py freeze --run-dir Aya_confirmed
    python run_exp4.py heldout --run-dir Aya_confirmed
    python run_exp4.py summarize --run-dir Aya_confirmed

The optional score-backend shared uses a differentiable native prefix cache, with real-model parity gates. It is an optimisation, not a different attribution method. Direct backend is available. Lock is immutable, includes script/runtime/model hashes and every data split SHA-256. Every registered development pair must be attempted before freeze. Heldout stage cannot run without sealed development-only policy; no held-out full-swap or exact-mask effect participates in selection. Resume calibrate or heldout without rewriting lock; per-pair heldout commits are atomic. The default uses one strictly aligned pair per each of 20 independent families/language, with exclusions retained. More pairs per family can be registered before outputs. Use --languages sw or en for a transparent prespecified single-language run; do not pool native and quantized runtimes.

Primary endpoints: fresh complete grammar-constrained generated answers with recipient ledger recovery, retention of official and separate facts, collateral errors, same-condition donor control, identity, leakage, exact terminated candidate margins. Five decoding seeds (17,29,43,71,101) and greedy separately; random selection has five prespecified random policies. Raw JSONL includes actual generated text, token IDs, normal termination, seed, identities, chosen position indices, all exclusions, full teacher-forced score controls performed after policy seal, candidate scores and timings. Held-out full prompt swap is not used to rank masks.

## Engineering verification only
- test_prospective.py: six pure logic tests.
- engineering_fixture.py: creates small random Qwen3 fixture and synthetic prompts; this is not scientific data.
- engineering_fixture/run: direct backend tested register, calibration, freeze, held-out pipeline, summary; 42/42 fixture rows measured (seven selectors by six decoding modes). This measures no property of the real study checkpoints.
- shared_prefix_gradient.py and check_shared_prefix_engineering.py: mathematically exact candidate logp and gradient sharing of intervened context; 20 random-Qwen3 and random-Cohere2 parity records, zero candidate LP error, max relative gradient error ~1.53e-6, all passed. Before real-model use validate on actual native checkpoint as specified in PROTOCOL.md.
- Runtime estimate: prior archived actual Tiny Aya CPU intervention tests took about 6,400 seconds per measured pair (90 candidate gradient calls and ~650 candidate scores). Shared-prefix optimisation reduces candidate prefix repetition dramatically but actual wall-time speedup on real model unmeasured; don't extrapolate random fixture speed to full study model.


The primary scientific registration must omit the optional punctuation supplement unless separately approved as an explicit sensitivity. The extra 11 variants remain drafts; punctuation is itself a possible intervention, not merely semantic-preserving padding. Literal boundaries and exact cue punctuation are logged.

Actual old-pair Tiny Aya native BF16 CPU engineering attempt (not new study): exact checkpoint loaded in 3.55s, 36 layers, midpoint18, two actual 566-token prompt forwards took 459.27s. AVX2 BF16 is impractically slow. Parent stopped before any candidate LP or gradient parity result; no actual backend parity claim. See aya_old_pair_engineering/events.jsonl. FP32 should be attempted only after quantized GPU jobs finish and adequate RAM for 13.4GB weights plus activations is available.
