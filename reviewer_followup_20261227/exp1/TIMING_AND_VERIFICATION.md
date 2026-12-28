# Actual generation timing and verification

Final per-job timing from runner logs; generation times are approximate products of the recorded rounded rate and sample count. They exclude model checksums, loading, rendered-token preflight, report creation and transfers. All inference was serial on the local RTX2060 via llama.cpp Vulkan, exact archived weights and runtime.

| Model | Language | Phase | Actual rows | s/response | Approx minutes |
|---|---|---|---:|---:|---:|
| Qwen3-4B | Kiswahili | main | 4,440 | 0.144 | 10.66 |
| Qwen3-4B | English | main | 4,440 | 0.115 | 8.51 |
| Tiny Aya Global | Kiswahili | main | 4,440 | 0.220 | 16.28 |
| Tiny Aya Global | English | main | 4,440 | 0.208 | 15.39 |
| AfriqueQwen3.5-4B | Kiswahili | main | 4,440 | 0.197 | 14.58 |
| AfriqueQwen3.5-4B | English | main | 4,440 | 0.188 | 13.91 |
| Qwen3-4B | Kiswahili | whitespace | 2,592 | 0.148 | 6.39 |
| AfriqueQwen3.5-4B | Kiswahili | whitespace | 2,592 | 0.199 | 8.60 |
| Tiny Aya Global | Kiswahili | whitespace | 2,592 | 0.216 | 9.33 |

Total actual rows: 34,416; approximate generation time 103.65 minutes. Main 26,640 and whitespace 7,776. All nine strata independently verified by verify_exp1.py. The three unchanged cells repeated during each whitespace crossover are included in the generation total, not counted as new unique prompts; 3,888/3,888 exact render and text/stop parity against the parent run. Across all six main strata, 1,296/1,296 archived greedy reference render and text/stop parity. Across 6,480 archived stochastic reference repeats, render parity 6,480; text+stop 6,415; correctness 6,446. Sampling variation due to runtime/order/numerical details is retained, not silently replaced by archival seed outputs.

GPU was released: both serial command sessions exited 0 and nvidia-smi returned 0 MiB / 0%. Experiment 2 received explicit handoff; no competing live Experiment 1 job remains.
