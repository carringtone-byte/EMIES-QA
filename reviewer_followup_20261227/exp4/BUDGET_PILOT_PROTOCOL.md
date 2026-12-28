# Experiment 4: 12-hour programme bounded prospective pilot

**Status: prepared and prospectively registered; actual native model not run.**
User's 12-hour cap begins 23:35 EAT 27 December and ends 11:35 EAT
28 December. This pilot reserves the final hour for reporting: compute hard
cutoff **07:35 UTC (10:35 EAT)**. Use only after explicit GPU handoff from E2/E3.
No extra downloads, no concurrent large model, and no public repository change.
The entire original E4 still requires the larger battery; this is not a claim
of full execution, causal recovery, bilingual validation, or generalization.

## Prospectively fixed data and priority

The exact native local Qwen3-4B tokenizer (publisher revision
`1cfa9a7208912126459214e8b04321603b3df60c`) was used **only for tokenization**.
EN preflight: 64/64 development and 96/96 heldout pair candidates strictly
aligned, all 8/8 and 12/12 families. SW preflight: 32/64 development and 56/96
heldout candidates, 4/8 and 7/12 families. Selection is first prospectively
counterbalanced aligned pair within family based solely on token alignment,
not model outputs. No E2 outcome file or heldout effect opened when registering.

| Tier | Development | Heldout | SHA-256 of LOCK |
|---|---|---|---|
| EN (first) | en:F00:00:recipient_values_0, en:F03:11:recipient_values_1 | en:F01:10:recipient_values_1, en:F02:01:recipient_values_0 | b075b407f55135f9619ba38902ed7b9be7f50430ada073247d7a3a3bc4097350 |
| SW optional | sw:F00:00:recipient_values_0, sw:F07:11:recipient_values_1 | sw:F01:10:recipient_values_1, sw:F02:01:recipient_values_0 | f7555a12184eb5ec41d59adb1818ea751b351540f52bf4d7bec952d192da4070 |

SW is owner-authorized **unvalidated draft** (23:41 EAT Dec 27), not actual
human linguistic validation. No bilingual qualification or validated-language
effect claim follows. EN derives from prospectively frozen independently
authored EN source with structural neutral substitutions. Both use literal one
space boundaries, no punctuation supplement; recipient/donor four values
disjoint, excluding abstention 0 and numerical-neighbor patch positions.

## Reduced causal battery

One fixed layer input at floor(3L/4)=27 for 36-layer native Qwen. No selected
layer claim; this explicitly replaces the broad layer-scale sweep. Three
non-numeric homologous tokens per intervention; dev-only average family
percentile ranks for structural slots, deterministic tie breaking, exactly
three different token positions, no heldout position substitution. Seal only
if both registered dev families successfully pass technical controls and
all 4 methods can choose common distinct slots. Heldout opened only after
immutable policy and dev trace hashes seal.

Each selector receives a weighted basic pass budget of four: signed
two-midpoint IG (two forward+backward evaluations); local gradient and two
exact masked score attempts; norm ranking and four exact mask attempts;
random four-mask search. All exact-replay methods choose from the same
aligned slot universe; random masks deterministically seeded by pair ID.
This is a **logical approximate forward/backward-pass budget, not measured
equal FLOPs or exact wall-time**. Actual counts/time separately saved.
Only ledger complete terminated candidate margins are scored; heldout
official and separate facts tested with **actual complete generation**,
not just a margin. Ledger full native teacher-state, identity and empty
score controls (both complete margin and each candidate LP at unchanged tolerance) before interpretation; all tasks empty and identity generated
token IDs must match. Same-condition donor control, neutral baselines for
recipient/donor, recipient selective recovery, official/separate collateral
errors, donor-value leakage, abstention, termination. First registered heldout
family F01 greedy + original seeds 17,29,43,71,101; F02 greedy, no seed
pooling or fake independent family count. Max 28 measured final rows per
language = four methods x (6 modes F01 plus one mode F02). Any unaligned,
failed or unfinished operation/pair explicitly omitted from scientific
denominator and retained in status/raw trace. This tiny family battery is
feasibility evidence only, insufficient for population-level inference.

## Runtime and hard stops

E3 verified publisher weights on D: only; register never opens model weights.
Run exact rehash before actual model. Once GPU is confirmed free:

```powershell
cd C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp4
$py='C:\Users\researcher\AppData\Local\Programs\Python\Python310\python.exe'
& $py budget_exp4.py run --run-dir Qwen4_EN_12h_pilot_v5 --runtime resident16 --threads 4 --candidate-batch 1 --gate-json ..\exp3\native_12h_budget\cross_precision_gate.json --gpu-window-authorized --budget-minutes 165 --hard-stop-utc 2026-12-28T07:35:00Z
```

`--gate-json` path must be actual E3 complete numerical/behavioral FP16-vs-BF16
sentinel comparison from E3 bounded controller and matching sibling `bf16_cpu.jsonl` and `fp16_offload.jsonl`, not fixture results. The precise E3 schema is complete+passed, exactly two measured sentinel rows, candidate/valid LP <=.06, margin <=.12. E3 CPU BF16 scores are direct teacher-forced; resident FP16 teacher-forced LPs are compared like-for-like, and resident cached AR-vs-direct TF separately gated (no BF16 cached AR parity claim).
If E3's substantive SW treatment effect fails but technical exact native
runtime controls pass, standalone EN pilot remains a separately labeled
prospective diagnostic, not replication of E3. If E3 numerical sentinel
gate fails, do **not** run resident/offload native mechanism as equivalent.
CPU32 direct model only with >=20 GiB free; CPU16 >=12 GiB (slow AVX2 BF16).
Neither CPU path inherits the BF16-vs-FP16 gate or validates bilingual
generalization. Its actual within-runtime direct and shared numerical gradient
controls must pass. Keep different runtimes separate; abort if unavailable.

Preferred resident16 is an **untested actual GPU path**, engineered because
Accelerate auto-map can retain temporary offloaded suffix weights in the
autograd graph and OOM 6 GiB RTX. Explicit FP16 resident nine late Qwen layers
~1.82 GB and tied head/embed ~0.78 GB (~2.60 GB parameter bytes estimate),
norm/rotary resident; prefix offloaded to CPU through ordinary model dispatch.
Never move dispatched model globally. Check GPU >=5 GiB free and CPU >=9 GiB
before load. Re-run actual old E3 sentinel outputs and all valid-path logits /
candidate+EOS scores against CPU BF16 (same IDs, candidate/valid LP <=.06 nats,
margin <=.12); changed map cannot inherit endpoint equivalence silently. Then
compare actual complete-score/gradient through complete native model hook and
manual resident suffix at cut27, candidate LP <=.02 nats and gradient relative
error <=1% or abs <=1e-5. Native capture and shared-prefix endpoint/midpoint
and sparse-replay audits use the same existing E4 thresholds. No actual
GPU forward, backward, memory peak or throughput has been verified yet.
Any failure/OOM is diagnostic, stop; do not adjust tolerances. Auto-map
offload16 mode exists but direct hook backward is unverified/riskier,
not recommended.

Supervisor starts a single child and forcibly terminates its exact PID at min
(now + budget_minutes, supplied hard stop, 07:35 UTC), never another process.
Worker checks clock before operations; records actual timestamps, raw
generation and full candidate scores in atomic per-event JSON, then commits
completed pair results atomically. Incomplete pair events are recoverable but
not counted. Runtime locked on first attempt; identical runtime resume only.
Every attempted complete dev family must commit before policy freeze.
Absolute deadline cannot be extended by CLI. Use
`python budget_exp4.py summarize --run-dir RUN` to inspect counts/status.

Priority 1: actual E3 native technical gate, EN two dev/calibration pairs and
seal. Priority 2: EN F01 heldout six modes and F02 greedy. Priority 3: SW
(optional) only when EN completed and remaining pre-cutoff time >=1.25x
measured EN wall-time (plus any model-load/gate overhead not already in EN
timing). Same command with run-dir Qwen4_SW_12h_pilot_v5. No time-based
selection of more favorable cases. If budget insufficient, record exact
partial traces and blocked status rather than relax controls.

Time remains conditional on actual E3 benchmark. Approximately 51 native
prompt prefills per heldout family (12 unpatched baselines, 3 empties, 36
method/role/task replays), plus 9 native residual captures and two native
candidate captures for the ledger; shared deterministic memo avoids repeated
seed prefix computation. Additional ledger suffix margins on each method and
same-condition control. Each dev family evaluates 3 gradients/10 exact mask
scores aggregate and real numerical audits. Measure first dev family and
first heldout wall times; GPU-offload CPU/GPU transfer may dominate. Existing
actual Tiny Aya CPU BF16 forward ~230 s per prompt; CPU no feasibility promise
within three hours. EN fixture timing is not an estimate of real Qwen.

## Engineering only

Tiny random-model CPU fixtures v2–v5, repeated after gate integration: one synthetic dev and one synthetic
heldout, all 24 expected rows measured; policy sealed using dev only, four
methods each weighted budget four. Exact candidate score, capture, shared
gradient and identity controls run on random fixture. These prove software
path behavior, **not** scientific native model validity, GPU feasibility,
generalization, or recovery. Separate timeout fixture verifies time-stop
and incomplete pair non-counting. See engineering_fixture/budget_v2, budget_v3, budget_v4, budget_v5,
engineering_fixture/budget_v2_stop_fixture.

Original wider E4 code and protocol retained independently. This is a bounded
pilot, not replacement of reviewer-requested full Experiment 4.
