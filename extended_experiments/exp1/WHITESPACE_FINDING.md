# Qwen3-4B Kiswahili: whitespace rival tested behaviorally

The exact historical neutral cue has two ASCII spaces between its ending period and question. The mention-only cue has one. The original 17/24 versus 0/24 comparison therefore changes both wording and its separator. A prior archived tokenizer-only screening script had recorded the imbalance; the new 2 × 3 generation crossover measures its behavioral effect.

| Cue | Single space | Double space | Double − single |
|---|---:|---:|---:|
| Original no cue | 7/24 | 17/24 | +10/24 |
| Original mention | 0/24 | 13/24 | +13/24 |
| Neutral paraphrase | 6/24 | 17/24 | +11/24 |

All 72 original/variant ledger pairs are across the four historical families, with five sampling seeds plus greedy, all three query types. Repetition of the unchanged parent cells is exact for 1,296/1,296 generations (render hash, raw text, stop, correctness). Single-to-double adds exactly one rendered token for all 24 worlds within each cue, hence the observed intervention is not an abstract space-only mechanism: it changes tokenization/count and successor positions.

| Five-seed paired ledger contrast | Mean ± sample SD (pp) |
|---|---:|
| no cue: single − double | −41.67 ± 0.00 |
| mention: single − double | −55.00 ± 3.49 |
| neutral paraphrase: single − double | −45.00 ± 1.86 |
| balanced lexical mention − no cue, single | −27.50 ± 2.28 |
| balanced lexical mention − no cue, double | −14.17 ± 3.73 |
| balanced neutral paraphrase − no cue, single | −1.67 ± 2.28 |
| balanced neutral paraphrase − no cue, double | +1.67 ± 2.28 |

Greedy single-minus-double yields no gains in any of the three cues; all changes are losses, across every family. Under the double-space matched comparison, neutral paraphrases recover precisely the 17/24 baseline. The original 17-correct to 0-correct discrepancy decomposes differently along the two possible paths: first remove a space (10 losses), then name the field (7 losses), or first name the field at two spaces (4 losses), then remove a space (13 losses). That interaction precludes uniquely attributing all 17 losses to either cause. The actual balanced field-name effect remains nonzero but substantially smaller and appears context-sensitive; its lexical/semantic mechanism has not been identified.

The largest source-pattern change is that single-space ledger errors disproportionately choose instrument readings; the metalinguistic present-numeric cue instead frequently selects the unrelated number. Keep these distinct in mechanistic interpretations. The metalinguistic existing versus absent numeric contrast is independent of the historical separator imbalance: both novel arms use the same wrapper and separator, and rendered lengths match all 24 worlds. Both collapse lexical ledger accuracy relative to generic labels; an absent field's mention is enough to interfere, so evidence existence is not necessary.

The original paper's numeric reference contrast remains correctly reproduced, but it cannot be described as a pure field-name effect. This crossover, a post-hoc behavioral test, is a correction to the original causal framing, not an additional independent generalization experiment. Native patching must separately examine lexical and separator conditions (including alignment exclusions).


## Separating a residual lexical effect at equal spacing and token length

Same-spacing original mention versus original no-cue has only six exactly length-matched worlds; both greedy paired effects are zero on that single family. More informative is the original mention versus neutral paraphrase comparison, exactly equal rendered length and separator in 18/24 ledger worlds (families 0–2). At single space: mention 0/18, neutral 6/18, five-seed net losses -6,-6,-6,-6,-7 /18. At double space: mention 12/18, neutral 16/18, five-seed losses -5,-4,-3,-4,-3 /18. This retains evidence of a residual wording effect at matched total length, without claiming purely field repetition or linguistic salience. The neutral comparison is not the exact historic baseline; actual prompt pairs and task/token metadata are retained.
