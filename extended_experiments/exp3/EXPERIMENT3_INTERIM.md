# Experiment 3 interim scientific interpretation: distinguish cue wording from token-formatting effects

The native 4B replication is a **separate execution condition** from quantized Q4_K_M inference. The official publisher checkpoint `Qwen/Qwen3-4B`, pinned revision `1cfa9a7208912126459214e8b04321603b3df60c`, was downloaded and verified in the cloud. Native BF16 loading succeeded. The exact frozen Qwen3 rendered texts were checked against the quantized tokenizer: all 720 Exp1 renders have equal token counts and matching render SHA. This is input-level parity, not behavioral parity.

## Why the principal behavior is now a mixed-rendering effect

Experiment 1 established a fully paired whitespace crossover, controlling lexical cue and the separator immediately before the question independently. The original contrast used two spaces after the neutral/no-cue sentence but one after the mention sentence. On the actual quantized Kiswahili ledger task:

| Cue | One separating space | Two separating spaces |
|---|---:|---:|
| No cue | 7/24 | 17/24 |
| Existing-field mention | 0/24 | 13/24 |
| Neutral paraphrase | 6/24 | 17/24 |

The original effect of 17/24 to 0/24 cannot be attributed exclusively to field naming. At fixed separator, residual lexical effects remain (7/24 to 0/24, and 17/24 to 13/24), but simple separator changes alone produce large effects. The syntax-controlled generic label to existing numeric label changes 9/24 to 0/24; incorrect answer sources differ between original mention and generic numeric label. Thus the conditional lexical effects cannot be reduced to a single generic “field-name interference” circuit without more evidence.

## Aligned mechanism admissibility

Strict token alignment requires equal native token length, identical region index lists for both prompts, and all differing token IDs confined to the manipulated cue. On the frozen Qwen-family tokenizer:

- Original mixed lexical-plus-separator contrast: 12/24 ledger worlds pass strict alignment, all in families 0 and 1.
- Same-separator *pure lexical* none→mention: only 6/24 strict aligned ledger worlds, all family 3, for either delimiter.
- On that aligned family, actual quantized greedy lexical accuracy does not decrease (0/6→0/6 with one space; 1/6→1/6 with two spaces). Incorrect numeric answers can differ.
- Pure whitespace single/double pairs differ by one native token in all 24 worlds. They cannot enter equal-position full-prompt activation swaps without changing the intervention. No artificial padding/positional mapping was used to claim exact donor reconstruction across unequal sequences.

Consequently, a standard native equal-position residual swap of original matched prompts can localize sensitivity to the original mixed rendering under native parity; **it cannot separately establish the causal mechanism of whitespace-only interference or of pure field naming in the families where the lexical effect is observed.** A future unequal-length position-aligning causal intervention would need independently validated native prompt, attention-mask and position-ID controls.

## Native replication and compute

The preregistered native-to-quantized agreement condition requires complete greedy ledger endpoints over all 24 original worlds in both conditions, effects negative in both runtime conditions, an absolute effect difference no greater than 25 percentage points, and exact greedy answer agreement at least 75%. Five fixed decoding seeds measure sampling sensitivity—not training variance.

One early actual, independently rechecked native row (as reported by the cloud operator): SW family 0/world 00/original mention: gold 85; BF16 native response 13 (licensed-device value); pinned quantized response 37 (unlicensed-device value). Both incorrect. This single example is a runtime disagreement in which wrong source was selected, not an estimate of the cue effect. The complete parity gate must be evaluated on actual measured native rows before interpreting the principal-effect mechanisms.

The native cloud CPU model has ~4B parameters in BF16; no GPU. First same-length two-prompt prefill measured 67.13 s; first actually completed native row approximately 264.39 s with independent singleton control. Native one-token continuation is the bottleneck. Exact computational accelerations have been implemented and checked on tiny randomly initialized engineering fixtures only: grouped native prompt prefill, memoized deterministic generated-prefix logits with separate RNG per decoding seed, native causal future-query padding (take real query logits and crop dummy future K/V), full-prompt residual intervention's exact hybrid native cache equivalence, upper suffix recomputation for partial regional patches, and weighted gradient batching. Each accelerated scientific path is gated by actual native raw-logit/complete-candidate-probability/normal-output parity; implementation fixtures are not evidence about the 4B model.

## Reporting standard

A complete principal-effect mechanistic result needs the native behavioral gate, all reciprocal layer scans on the declared aligned worlds, direct controls (identity, empty mask, teacher-forced full sequence), and native full terminated answer scores. Region swaps determine localization only for the mixed original contrast; attribution comparisons use the same nonzero-delta mask eligibility, exact k budget, and five random seeds. Actual generated responses and failures are retained. Any unmeasured stage, failed numerical control, unequal-token pair, incomplete native gate or resource limit must remain explicit. In particular, no tiny-fixture parity result can substitute for the main checkpoint.
