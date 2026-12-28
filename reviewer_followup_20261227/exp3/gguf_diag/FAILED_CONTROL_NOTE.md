# Separate CPU GGUF diagnostic: failed numerical control (actual run 27 Dec 2026)

This is a separate pinned Qwen3-4B Q4_K_M CPU backend diagnostic. It does not satisfy the requested native BF16/FP32 activation-patching experiment or its native-GGUF behavior gate. No layer or region intervention was interpreted: the preregistered baseline control failed.

## Actual observed endpoint

Prespecified development-enriched mixed cue-plus-separator pair, family 0/world 01, Kiswahili ledger gold 98. Original quantized Vulkan generation was 98→16, with the same renderer SHA and token IDs; CPU runtime was pinned to the same Q4_K_M bytes, with CPU backend (2 threads, no GPU). The CPU generated 98→63 under greedy and all five decoding seeds (17, 29, 43, 71, 101), all terminated normally. Thus the pair's accuracy flip reproduced, but the incorrect source differed: the Vulkan output 16 is an unlicensed instrument reading; CPU output 63 is the licensed instrument/official reading. Neither is the requested ledger value.

Cached autoregressive complete-answer log probabilities, including normal EOG probability mass (all six native GGUF EOG token IDs):

| Candidate | No cue | Mention |
|---|---:|---:|
| 0 | -44.1467507577 | -37.1292676403 |
| 16 | -44.0304614810 | -32.4309078092 |
| 63 | -36.9489430207 | -28.0642646330 |
| 78 | -34.3921376502 | -36.6665751877 |
| 98 | -19.6298710649 | -37.4138063705 |

Cached gold-v-rival margin 14.6874603605→-9.3624511551. Read-only activation capture vs no-capture run gave candidate LP max absolute discrepancy **0.0** and exact greedy generation parity. However the independent direct teacher-forced full-sequence candidate LP comparison had max absolute discrepancy **1.0736714778 nats**, versus predeclared tolerance 0.02. This invalidates treating the cached/incremental and full-sequence teacher-forced score paths as numerically interchangeable under this quantized backend. The raw cached scores and generated responses remain actual observations, not a validated mechanism result. The run ended with `controls_failed`; zero validated cut/mask rows. It did not save the individual direct teacher-forced LPs, so they cannot be reconstructed from the maximum discrepancy.

## Runtime and resource notes

Model digest 7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5. CPU llama.cpp build pinned to previous 12602/418fe97b5 via local CPU DLLs; runtime metadata and exact source/executable hashes retained. CPU context 512, threads and batch threads 2, `n_gpu_layers=0`. Explicit direct session invoked:
`gguf_reciprocal_complete_diagnostic.exe <Qwen3-4B-Q4_K_M.gguf> <official CPU DLL directory> frozen_quantized_pairs.json 0 1 18 2 1 both`.
The earlier detached wrapper failed silently before model load; its empty logs are preserved, and the direct process subsequently emitted runtime and endpoint JSONL. Observed endpoint run time 247.331 s after model loaded. During a precise 30 s concurrent Aya generation monitor, measured .21149s/job vs .207 baseline (+2.2%); no material throughput degradation. Available RAM dropped to 7.9748GB during Afrique model loading; diagnostic had completed its failed endpoint and the process exited normally. No repeat was made.

## Next distinct validation

A separate autoregressive-score follow-up may compare serialized cache restoration to independent fresh prompt prefill plus sequential native continuation for every candidate, with all direct teacher-forced scores independently recorded. This would check numerical correctness of the actual autoregressive scoring path rather than assert equivalence with a different full-sequence path. Keep original failure unchanged; run optional follow-up only when resource gate allows and report as separate diagnostic. The native exact BF16/FP32 result remains open.

