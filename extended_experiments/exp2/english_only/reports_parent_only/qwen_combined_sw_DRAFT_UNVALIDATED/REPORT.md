# Experiment 2 result report (parent only)

English frozen data plus owner-authorized Kiswahili draft, NOT linguistically validated; SW analyses exploratory

Prespecified primary: Original prespecified Kiswahili scope-0 greedy Qwen3 ledger mention-minus-no cue contrast; draft exploratory result only, not a confirmatory linguistic generalization

Model performance on 90/100 pooled and at least 15/20 each control category assessed separately in each language. No bilingual linguistic validation or bilingual qualification claim.

All effects are differences in exact answer accuracy. Seed repetitions are not independent families. No withheld data are shared with E4 selectors.

## Qwen3-4B / en / 101

Rows 4780/4780 | evaluated-language qualification: True | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 20/20 |
| source1 | 20/20 |
| ledger | 19/20 |
| separate | 20/20 |
| unknown | 20/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 89/120 | 41/120 | 117/120 | 30/120 |
| 0:ledger_mention | 90/120 | 47/120 | 116/120 | 35/120 |
| 0:lookup | 94/120 | 37/120 | 116/120 | 26/120 |
| 0:mention | 94/120 | 27/120 | 115/120 | 22/120 |
| 0:neutral_paraphrase | 94/120 | 37/120 | 115/120 | 29/120 |
| 0:no_cue | 96/120 | 46/120 | 114/120 | 36/120 |
| 0:nonnumeric_absent | 93/120 | 40/120 | 110/120 | 27/120 |
| 0:nonnumeric_present | 90/120 | 44/120 | 112/120 | 32/120 |
| 0:numeric_absent | 89/120 | 36/120 | 110/120 | 24/120 |
| 0:numeric_present | 93/120 | 34/120 | 98/120 | 23/120 |
| 1:lookup | 92/120 | 32/120 | 113/120 | 24/120 |
| 1:mention | 91/120 | 22/120 | 116/120 | 18/120 |
| 1:no_cue | 93/120 | 39/120 | 114/120 | 30/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 5 | 7 | -1.667 | [-8.333,4.167] | 0.796875 |
| 0 | mention - no_cue | ledger | 20/20 | 0 | 19 | -15.833 | [-24.167,-8.333] | 0.00195312 |
| 0 | mention - no_cue | separate | 20/20 | 1 | 0 | 0.833 | [0.000,2.500] | 1 |
| 0 | mention - no_cue | joint | 20/20 | 3 | 17 | -11.667 | [-19.167,-4.167] | 0.0117188 |
| 0 | lookup - no_cue | official | 20/20 | 4 | 6 | -1.667 | [-7.500,4.167] | 0.796875 |
| 0 | lookup - no_cue | ledger | 20/20 | 3 | 12 | -7.500 | [-15.000,-1.667] | 0.0625 |
| 0 | lookup - no_cue | separate | 20/20 | 4 | 2 | 1.667 | [-3.333,6.667] | 0.75 |
| 0 | lookup - no_cue | joint | 20/20 | 4 | 14 | -8.333 | [-16.667,-0.833] | 0.09375 |
| 0 | lookup - mention | official | 20/20 | 5 | 5 | 0.000 | [-5.000,5.000] | 1 |
| 0 | lookup - mention | ledger | 20/20 | 12 | 2 | 8.333 | [0.833,17.500] | 0.125 |
| 0 | lookup - mention | separate | 20/20 | 3 | 2 | 0.833 | [-4.167,5.833] | 1 |
| 0 | lookup - mention | joint | 20/20 | 9 | 5 | 3.333 | [-3.333,11.667] | 0.65625 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 2 | 4 | -1.667 | [-5.833,1.667] | 0.75 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 2 | 11 | -7.500 | [-16.667,0.000] | 0.15625 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 2 | 1 | 0.833 | [-1.667,3.333] | 1 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 4 | 11 | -5.833 | [-15.000,2.500] | 0.310547 |
| 0 | numeric_present - numeric_absent | official | 20/20 | 5 | 1 | 3.333 | [-0.833,8.333] | 0.3125 |
| 0 | numeric_present - numeric_absent | ledger | 20/20 | 6 | 8 | -1.667 | [-10.833,5.833] | 0.875 |
| 0 | numeric_present - numeric_absent | separate | 20/20 | 5 | 17 | -10.000 | [-24.167,2.500] | 0.226562 |
| 0 | numeric_present - numeric_absent | joint | 20/20 | 7 | 8 | -0.833 | [-10.000,7.500] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | official | 20/20 | 1 | 4 | -2.500 | [-6.667,1.667] | 0.5 |
| 0 | nonnumeric_present - nonnumeric_absent | ledger | 20/20 | 5 | 1 | 3.333 | [-1.667,10.000] | 0.5 |
| 0 | nonnumeric_present - nonnumeric_absent | separate | 20/20 | 2 | 0 | 1.667 | [0.000,4.167] | 0.5 |
| 0 | nonnumeric_present - nonnumeric_absent | joint | 20/20 | 6 | 1 | 4.167 | [0.000,9.167] | 0.1875 |
| 0 | numeric_present - nonnumeric_present | official | 20/20 | 4 | 1 | 2.500 | [-0.833,5.833] | 0.375 |
| 0 | numeric_present - nonnumeric_present | ledger | 20/20 | 1 | 11 | -8.333 | [-16.667,-0.833] | 0.09375 |
| 0 | numeric_present - nonnumeric_present | separate | 20/20 | 2 | 16 | -11.667 | [-23.333,-0.833] | 0.078125 |
| 0 | numeric_present - nonnumeric_present | joint | 20/20 | 1 | 10 | -7.500 | [-15.000,-0.833] | 0.125 |
| 0 | numeric_absent - nonnumeric_absent | official | 20/20 | 1 | 5 | -3.333 | [-8.333,0.833] | 0.375 |
| 0 | numeric_absent - nonnumeric_absent | ledger | 20/20 | 5 | 9 | -3.333 | [-11.667,5.000] | 0.574219 |
| 0 | numeric_absent - nonnumeric_absent | separate | 20/20 | 3 | 3 | 0.000 | [-5.833,6.667] | 1 |
| 0 | numeric_absent - nonnumeric_absent | joint | 20/20 | 6 | 9 | -2.500 | [-11.667,5.833] | 0.724609 |
| 0 | ledger_mention - generic_label | official | 20/20 | 4 | 3 | 0.833 | [-3.333,5.000] | 1 |
| 0 | ledger_mention - generic_label | ledger | 20/20 | 9 | 3 | 5.000 | [-1.667,13.333] | 0.375 |
| 0 | ledger_mention - generic_label | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | ledger_mention - generic_label | joint | 20/20 | 8 | 3 | 4.167 | [-2.500,12.500] | 0.5 |
| 0 | numeric_present - generic_label | official | 20/20 | 6 | 2 | 3.333 | [0.000,7.500] | 0.21875 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 6 | 13 | -5.833 | [-17.500,5.000] | 0.429688 |
| 0 | numeric_present - generic_label | separate | 20/20 | 1 | 20 | -15.833 | [-30.000,-4.167] | 0.03125 |
| 0 | numeric_present - generic_label | joint | 20/20 | 5 | 12 | -5.833 | [-18.333,4.167] | 0.5 |
| 0 | generic_label - no_cue | official | 20/20 | 3 | 10 | -5.833 | [-12.500,0.000] | 0.148438 |
| 0 | generic_label - no_cue | ledger | 20/20 | 3 | 8 | -4.167 | [-10.833,1.667] | 0.367188 |
| 0 | generic_label - no_cue | separate | 20/20 | 3 | 0 | 2.500 | [0.000,6.667] | 0.5 |
| 0 | generic_label - no_cue | joint | 20/20 | 3 | 9 | -5.000 | [-11.667,1.667] | 0.246094 |
| 1 | mention - no_cue | official | 20/20 | 3 | 5 | -1.667 | [-6.667,2.500] | 0.75 |
| 1 | mention - no_cue | ledger | 20/20 | 0 | 17 | -14.167 | [-20.833,-8.333] | 0.000488281 |
| 1 | mention - no_cue | separate | 20/20 | 3 | 1 | 1.667 | [-1.667,5.833] | 0.75 |
| 1 | mention - no_cue | joint | 20/20 | 3 | 15 | -10.000 | [-16.667,-4.167] | 0.00976562 |
| 1 | lookup - no_cue | official | 20/20 | 4 | 5 | -0.833 | [-6.667,5.000] | 1 |
| 1 | lookup - no_cue | ledger | 20/20 | 4 | 11 | -5.833 | [-16.667,3.333] | 0.382812 |
| 1 | lookup - no_cue | separate | 20/20 | 3 | 4 | -0.833 | [-7.500,5.000] | 1 |
| 1 | lookup - no_cue | joint | 20/20 | 5 | 11 | -5.000 | [-15.000,4.167] | 0.445312 |
| 1 | lookup - mention | official | 20/20 | 4 | 3 | 0.833 | [-3.333,5.833] | 1 |
| 1 | lookup - mention | ledger | 20/20 | 15 | 5 | 8.333 | [-1.667,19.167] | 0.193848 |
| 1 | lookup - mention | separate | 20/20 | 2 | 5 | -2.500 | [-8.333,1.667] | 0.75 |
| 1 | lookup - mention | joint | 20/20 | 12 | 6 | 5.000 | [-4.167,13.333] | 0.378906 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## Qwen3-4B / sw / 101

Rows 3340/3340 | evaluated-language qualification: False | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 16/20 |
| source1 | 17/20 |
| ledger | 18/20 |
| separate | 8/20 |
| unknown | 20/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 22/120 | 66/120 | 109/120 | 12/120 |
| 0:lookup | 16/120 | 67/120 | 116/120 | 5/120 |
| 0:mention | 20/120 | 67/120 | 97/120 | 9/120 |
| 0:neutral_paraphrase | 21/120 | 72/120 | 109/120 | 12/120 |
| 0:no_cue | 20/120 | 68/120 | 101/120 | 10/120 |
| 0:numeric_present | 17/120 | 44/120 | 112/120 | 8/120 |
| 1:lookup | 21/120 | 62/120 | 116/120 | 10/120 |
| 1:mention | 21/120 | 59/120 | 97/120 | 9/120 |
| 1:no_cue | 24/120 | 63/120 | 105/120 | 10/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 3 | 3 | 0.000 | [-4.167,5.000] | 1 |
| 0 | mention - no_cue | ledger | 20/20 | 8 | 9 | -0.833 | [-9.167,7.500] | 1 |
| 0 | mention - no_cue | separate | 20/20 | 3 | 7 | -3.333 | [-11.667,2.500] | 0.6875 |
| 0 | mention - no_cue | joint | 20/20 | 3 | 4 | -0.833 | [-5.833,3.333] | 1 |
| 0 | lookup - no_cue | official | 20/20 | 2 | 6 | -3.333 | [-7.500,1.667] | 0.359375 |
| 0 | lookup - no_cue | ledger | 20/20 | 10 | 11 | -0.833 | [-9.167,7.500] | 1 |
| 0 | lookup - no_cue | separate | 20/20 | 16 | 1 | 12.500 | [3.333,25.000] | 0.03125 |
| 0 | lookup - no_cue | joint | 20/20 | 2 | 7 | -4.167 | [-8.333,0.000] | 0.125 |
| 0 | lookup - mention | official | 20/20 | 1 | 5 | -3.333 | [-7.500,0.000] | 0.21875 |
| 0 | lookup - mention | ledger | 20/20 | 10 | 10 | 0.000 | [-8.333,8.333] | 1 |
| 0 | lookup - mention | separate | 20/20 | 20 | 1 | 15.833 | [3.333,30.000] | 0.0625 |
| 0 | lookup - mention | joint | 20/20 | 2 | 6 | -3.333 | [-6.667,0.000] | 0.21875 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 2 | 1 | 0.833 | [-2.500,5.000] | 1 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 5 | 1 | 3.333 | [0.000,7.500] | 0.21875 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 8 | 0 | 6.667 | [1.667,13.333] | 0.0625 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 3 | 1 | 1.667 | [-1.667,5.833] | 0.75 |
| 0 | numeric_present - generic_label | official | 20/20 | 1 | 6 | -4.167 | [-10.000,0.833] | 0.25 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 4 | 26 | -18.333 | [-30.833,-6.667] | 0.015625 |
| 0 | numeric_present - generic_label | separate | 20/20 | 7 | 4 | 2.500 | [-5.833,11.667] | 0.8125 |
| 0 | numeric_present - generic_label | joint | 20/20 | 2 | 6 | -3.333 | [-10.000,1.667] | 0.5 |
| 0 | generic_label - no_cue | official | 20/20 | 6 | 4 | 1.667 | [-4.167,8.333] | 0.796875 |
| 0 | generic_label - no_cue | ledger | 20/20 | 8 | 10 | -1.667 | [-9.167,6.667] | 0.842285 |
| 0 | generic_label - no_cue | separate | 20/20 | 9 | 1 | 6.667 | [1.667,13.333] | 0.0625 |
| 0 | generic_label - no_cue | joint | 20/20 | 6 | 4 | 1.667 | [-2.500,6.667] | 0.75 |
| 1 | mention - no_cue | official | 20/20 | 3 | 6 | -2.500 | [-6.667,0.833] | 0.5 |
| 1 | mention - no_cue | ledger | 20/20 | 5 | 9 | -3.333 | [-10.000,3.333] | 0.492188 |
| 1 | mention - no_cue | separate | 20/20 | 1 | 9 | -6.667 | [-16.667,0.000] | 0.25 |
| 1 | mention - no_cue | joint | 20/20 | 2 | 3 | -0.833 | [-3.333,1.667] | 1 |
| 1 | lookup - no_cue | official | 20/20 | 4 | 7 | -2.500 | [-5.833,0.833] | 0.375 |
| 1 | lookup - no_cue | ledger | 20/20 | 11 | 12 | -0.833 | [-9.167,7.500] | 1 |
| 1 | lookup - no_cue | separate | 20/20 | 14 | 3 | 9.167 | [-1.667,22.500] | 0.25 |
| 1 | lookup - no_cue | joint | 20/20 | 4 | 4 | 0.000 | [-5.000,5.000] | 1 |
| 1 | lookup - mention | official | 20/20 | 3 | 3 | 0.000 | [-3.333,4.167] | 1 |
| 1 | lookup - mention | ledger | 20/20 | 12 | 9 | 2.500 | [-7.500,11.667] | 0.749268 |
| 1 | lookup - mention | separate | 20/20 | 20 | 1 | 15.833 | [3.333,30.000] | 0.0625 |
| 1 | lookup - mention | joint | 20/20 | 4 | 3 | 0.833 | [-3.333,5.000] | 1 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## Qwen3-4B / en / 17

Rows 4780/4780 | evaluated-language qualification: True | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 20/20 |
| source1 | 20/20 |
| ledger | 19/20 |
| separate | 20/20 |
| unknown | 20/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 88/120 | 41/120 | 117/120 | 30/120 |
| 0:ledger_mention | 91/120 | 46/120 | 115/120 | 35/120 |
| 0:lookup | 92/120 | 36/120 | 116/120 | 26/120 |
| 0:mention | 95/120 | 25/120 | 116/120 | 22/120 |
| 0:neutral_paraphrase | 93/120 | 37/120 | 115/120 | 29/120 |
| 0:no_cue | 96/120 | 45/120 | 114/120 | 36/120 |
| 0:nonnumeric_absent | 92/120 | 38/120 | 110/120 | 25/120 |
| 0:nonnumeric_present | 90/120 | 44/120 | 112/120 | 32/120 |
| 0:numeric_absent | 88/120 | 35/120 | 110/120 | 23/120 |
| 0:numeric_present | 90/120 | 31/120 | 96/120 | 19/120 |
| 1:lookup | 93/120 | 32/120 | 113/120 | 24/120 |
| 1:mention | 94/120 | 21/120 | 116/120 | 17/120 |
| 1:no_cue | 94/120 | 37/120 | 114/120 | 28/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 4 | 5 | -0.833 | [-5.833,3.333] | 1 |
| 0 | mention - no_cue | ledger | 20/20 | 0 | 20 | -16.667 | [-25.833,-8.333] | 0.000976562 |
| 0 | mention - no_cue | separate | 20/20 | 2 | 0 | 1.667 | [0.000,4.167] | 0.5 |
| 0 | mention - no_cue | joint | 20/20 | 3 | 17 | -11.667 | [-20.833,-3.333] | 0.0253906 |
| 0 | lookup - no_cue | official | 20/20 | 4 | 8 | -3.333 | [-10.000,3.333] | 0.464844 |
| 0 | lookup - no_cue | ledger | 20/20 | 2 | 11 | -7.500 | [-15.000,-1.667] | 0.0625 |
| 0 | lookup - no_cue | separate | 20/20 | 4 | 2 | 1.667 | [-3.333,6.667] | 0.75 |
| 0 | lookup - no_cue | joint | 20/20 | 4 | 14 | -8.333 | [-16.667,-0.833] | 0.09375 |
| 0 | lookup - mention | official | 20/20 | 4 | 7 | -2.500 | [-7.500,3.333] | 0.5625 |
| 0 | lookup - mention | ledger | 20/20 | 12 | 1 | 9.167 | [2.500,16.667] | 0.046875 |
| 0 | lookup - mention | separate | 20/20 | 2 | 2 | 0.000 | [-5.000,5.000] | 1 |
| 0 | lookup - mention | joint | 20/20 | 9 | 5 | 3.333 | [-3.333,11.667] | 0.65625 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 2 | 5 | -2.500 | [-6.667,1.667] | 0.5 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 2 | 10 | -6.667 | [-15.833,0.833] | 0.203125 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 2 | 1 | 0.833 | [-1.667,3.333] | 1 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 4 | 11 | -5.833 | [-15.000,2.500] | 0.310547 |
| 0 | numeric_present - numeric_absent | official | 20/20 | 3 | 1 | 1.667 | [-1.667,5.833] | 0.75 |
| 0 | numeric_present - numeric_absent | ledger | 20/20 | 5 | 9 | -3.333 | [-12.500,4.167] | 0.626953 |
| 0 | numeric_present - numeric_absent | separate | 20/20 | 5 | 19 | -11.667 | [-26.667,1.667] | 0.15625 |
| 0 | numeric_present - numeric_absent | joint | 20/20 | 5 | 9 | -3.333 | [-12.500,5.000] | 0.632812 |
| 0 | nonnumeric_present - nonnumeric_absent | official | 20/20 | 1 | 3 | -1.667 | [-5.833,1.667] | 0.75 |
| 0 | nonnumeric_present - nonnumeric_absent | ledger | 20/20 | 6 | 0 | 5.000 | [0.000,11.667] | 0.25 |
| 0 | nonnumeric_present - nonnumeric_absent | separate | 20/20 | 2 | 0 | 1.667 | [0.000,4.167] | 0.5 |
| 0 | nonnumeric_present - nonnumeric_absent | joint | 20/20 | 7 | 0 | 5.833 | [1.667,10.000] | 0.03125 |
| 0 | numeric_present - nonnumeric_present | official | 20/20 | 2 | 2 | 0.000 | [-3.333,3.333] | 1 |
| 0 | numeric_present - nonnumeric_present | ledger | 20/20 | 1 | 14 | -10.833 | [-20.000,-3.333] | 0.0273438 |
| 0 | numeric_present - nonnumeric_present | separate | 20/20 | 2 | 18 | -13.333 | [-25.833,-2.500] | 0.0625 |
| 0 | numeric_present - nonnumeric_present | joint | 20/20 | 1 | 14 | -10.833 | [-20.000,-3.333] | 0.0273438 |
| 0 | numeric_absent - nonnumeric_absent | official | 20/20 | 1 | 5 | -3.333 | [-8.333,0.833] | 0.375 |
| 0 | numeric_absent - nonnumeric_absent | ledger | 20/20 | 4 | 7 | -2.500 | [-10.000,4.167] | 0.65625 |
| 0 | numeric_absent - nonnumeric_absent | separate | 20/20 | 3 | 3 | 0.000 | [-5.833,6.667] | 1 |
| 0 | numeric_absent - nonnumeric_absent | joint | 20/20 | 5 | 7 | -1.667 | [-10.000,5.833] | 0.84375 |
| 0 | ledger_mention - generic_label | official | 20/20 | 5 | 2 | 2.500 | [-1.667,7.500] | 0.53125 |
| 0 | ledger_mention - generic_label | ledger | 20/20 | 8 | 3 | 4.167 | [-1.667,10.833] | 0.375 |
| 0 | ledger_mention - generic_label | separate | 20/20 | 0 | 2 | -1.667 | [-5.000,0.000] | 1 |
| 0 | ledger_mention - generic_label | joint | 20/20 | 8 | 3 | 4.167 | [-1.667,10.833] | 0.375 |
| 0 | numeric_present - generic_label | official | 20/20 | 2 | 0 | 1.667 | [0.000,4.167] | 0.5 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 5 | 15 | -8.333 | [-20.000,2.500] | 0.230469 |
| 0 | numeric_present - generic_label | separate | 20/20 | 1 | 22 | -17.500 | [-31.667,-5.000] | 0.015625 |
| 0 | numeric_present - generic_label | joint | 20/20 | 3 | 14 | -9.167 | [-21.667,0.833] | 0.195312 |
| 0 | generic_label - no_cue | official | 20/20 | 3 | 11 | -6.667 | [-13.333,-0.833] | 0.09375 |
| 0 | generic_label - no_cue | ledger | 20/20 | 3 | 7 | -3.333 | [-9.167,1.667] | 0.398438 |
| 0 | generic_label - no_cue | separate | 20/20 | 3 | 0 | 2.500 | [0.000,6.667] | 0.5 |
| 0 | generic_label - no_cue | joint | 20/20 | 3 | 9 | -5.000 | [-11.667,1.667] | 0.246094 |
| 1 | mention - no_cue | official | 20/20 | 4 | 4 | 0.000 | [-5.833,5.833] | 1 |
| 1 | mention - no_cue | ledger | 20/20 | 0 | 16 | -13.333 | [-20.833,-6.667] | 0.000976562 |
| 1 | mention - no_cue | separate | 20/20 | 3 | 1 | 1.667 | [-1.667,5.833] | 0.75 |
| 1 | mention - no_cue | joint | 20/20 | 3 | 14 | -9.167 | [-15.833,-2.500] | 0.0239258 |
| 1 | lookup - no_cue | official | 20/20 | 5 | 6 | -0.833 | [-7.500,5.833] | 1 |
| 1 | lookup - no_cue | ledger | 20/20 | 6 | 11 | -4.167 | [-15.000,5.833] | 0.570312 |
| 1 | lookup - no_cue | separate | 20/20 | 3 | 4 | -0.833 | [-7.500,5.000] | 1 |
| 1 | lookup - no_cue | joint | 20/20 | 7 | 11 | -3.333 | [-14.167,6.667] | 0.667969 |
| 1 | lookup - mention | official | 20/20 | 4 | 5 | -0.833 | [-5.833,4.167] | 1 |
| 1 | lookup - mention | ledger | 20/20 | 16 | 5 | 9.167 | [-0.833,20.000] | 0.149414 |
| 1 | lookup - mention | separate | 20/20 | 2 | 5 | -2.500 | [-8.333,1.667] | 0.75 |
| 1 | lookup - mention | joint | 20/20 | 13 | 6 | 5.833 | [-3.333,15.833] | 0.335938 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## Qwen3-4B / sw / 17

Rows 3340/3340 | evaluated-language qualification: False | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 16/20 |
| source1 | 17/20 |
| ledger | 18/20 |
| separate | 8/20 |
| unknown | 20/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 18/120 | 63/120 | 107/120 | 9/120 |
| 0:lookup | 12/120 | 69/120 | 116/120 | 6/120 |
| 0:mention | 19/120 | 64/120 | 92/120 | 5/120 |
| 0:neutral_paraphrase | 20/120 | 71/120 | 107/120 | 11/120 |
| 0:no_cue | 17/120 | 65/120 | 97/120 | 5/120 |
| 0:numeric_present | 17/120 | 42/120 | 110/120 | 5/120 |
| 1:lookup | 16/120 | 62/120 | 113/120 | 7/120 |
| 1:mention | 18/120 | 57/120 | 96/120 | 7/120 |
| 1:no_cue | 23/120 | 62/120 | 105/120 | 9/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 2 | 0 | 1.667 | [0.000,4.167] | 0.5 |
| 0 | mention - no_cue | ledger | 20/20 | 8 | 9 | -0.833 | [-9.167,6.667] | 1 |
| 0 | mention - no_cue | separate | 20/20 | 2 | 7 | -4.167 | [-12.500,2.500] | 0.5 |
| 0 | mention - no_cue | joint | 20/20 | 2 | 2 | 0.000 | [-4.167,3.333] | 1 |
| 0 | lookup - no_cue | official | 20/20 | 0 | 5 | -4.167 | [-8.333,-0.833] | 0.125 |
| 0 | lookup - no_cue | ledger | 20/20 | 11 | 7 | 3.333 | [-3.333,10.000] | 0.48877 |
| 0 | lookup - no_cue | separate | 20/20 | 19 | 0 | 15.833 | [3.333,30.833] | 0.03125 |
| 0 | lookup - no_cue | joint | 20/20 | 4 | 3 | 0.833 | [-5.000,6.667] | 1 |
| 0 | lookup - mention | official | 20/20 | 0 | 7 | -5.833 | [-10.000,-1.667] | 0.03125 |
| 0 | lookup - mention | ledger | 20/20 | 10 | 5 | 4.167 | [-1.667,10.833] | 0.375 |
| 0 | lookup - mention | separate | 20/20 | 25 | 1 | 20.000 | [6.667,35.833] | 0.03125 |
| 0 | lookup - mention | joint | 20/20 | 6 | 5 | 0.833 | [-5.833,8.333] | 1 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 4 | 1 | 2.500 | [-0.833,5.833] | 0.375 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 7 | 1 | 5.000 | [0.833,10.000] | 0.109375 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 12 | 2 | 8.333 | [0.000,20.000] | 0.15625 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 6 | 0 | 5.000 | [1.667,9.167] | 0.0625 |
| 0 | numeric_present - generic_label | official | 20/20 | 3 | 4 | -0.833 | [-5.000,4.167] | 1 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 4 | 25 | -17.500 | [-28.333,-6.667] | 0.00878906 |
| 0 | numeric_present - generic_label | separate | 20/20 | 7 | 4 | 2.500 | [-5.000,10.833] | 0.6875 |
| 0 | numeric_present - generic_label | joint | 20/20 | 1 | 5 | -3.333 | [-8.333,0.833] | 0.3125 |
| 0 | generic_label - no_cue | official | 20/20 | 4 | 3 | 0.833 | [-4.167,5.833] | 1 |
| 0 | generic_label - no_cue | ledger | 20/20 | 8 | 10 | -1.667 | [-10.833,7.500] | 0.871094 |
| 0 | generic_label - no_cue | separate | 20/20 | 11 | 1 | 8.333 | [0.833,18.333] | 0.15625 |
| 0 | generic_label - no_cue | joint | 20/20 | 6 | 2 | 3.333 | [-1.667,9.167] | 0.40625 |
| 1 | mention - no_cue | official | 20/20 | 0 | 5 | -4.167 | [-10.000,0.000] | 0.25 |
| 1 | mention - no_cue | ledger | 20/20 | 5 | 10 | -4.167 | [-10.833,2.500] | 0.369141 |
| 1 | mention - no_cue | separate | 20/20 | 2 | 11 | -7.500 | [-20.000,0.833] | 0.25 |
| 1 | mention - no_cue | joint | 20/20 | 1 | 3 | -1.667 | [-4.167,0.000] | 0.5 |
| 1 | lookup - no_cue | official | 20/20 | 3 | 10 | -5.833 | [-10.000,-1.667] | 0.03125 |
| 1 | lookup - no_cue | ledger | 20/20 | 10 | 10 | 0.000 | [-9.167,8.333] | 1 |
| 1 | lookup - no_cue | separate | 20/20 | 14 | 6 | 6.667 | [-5.021,21.667] | 0.4375 |
| 1 | lookup - no_cue | joint | 20/20 | 4 | 6 | -1.667 | [-7.500,4.167] | 0.78125 |
| 1 | lookup - mention | official | 20/20 | 3 | 5 | -1.667 | [-6.667,3.333] | 0.75 |
| 1 | lookup - mention | ledger | 20/20 | 12 | 7 | 4.167 | [-5.000,14.167] | 0.521484 |
| 1 | lookup - mention | separate | 20/20 | 20 | 3 | 14.167 | [0.000,30.833] | 0.15625 |
| 1 | lookup - mention | joint | 20/20 | 4 | 4 | 0.000 | [-5.833,5.833] | 1 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## Qwen3-4B / en / 29

Rows 4780/4780 | evaluated-language qualification: True | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 20/20 |
| source1 | 20/20 |
| ledger | 19/20 |
| separate | 20/20 |
| unknown | 20/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 91/120 | 40/120 | 117/120 | 29/120 |
| 0:ledger_mention | 90/120 | 48/120 | 116/120 | 36/120 |
| 0:lookup | 94/120 | 38/120 | 116/120 | 26/120 |
| 0:mention | 94/120 | 28/120 | 115/120 | 21/120 |
| 0:neutral_paraphrase | 93/120 | 36/120 | 115/120 | 27/120 |
| 0:no_cue | 97/120 | 48/120 | 115/120 | 40/120 |
| 0:nonnumeric_absent | 93/120 | 42/120 | 111/120 | 29/120 |
| 0:nonnumeric_present | 90/120 | 42/120 | 112/120 | 29/120 |
| 0:numeric_absent | 89/120 | 35/120 | 111/120 | 23/120 |
| 0:numeric_present | 93/120 | 33/120 | 99/120 | 23/120 |
| 1:lookup | 93/120 | 32/120 | 113/120 | 24/120 |
| 1:mention | 91/120 | 22/120 | 117/120 | 18/120 |
| 1:no_cue | 94/120 | 38/120 | 115/120 | 30/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 4 | 7 | -2.500 | [-9.167,3.333] | 0.617188 |
| 0 | mention - no_cue | ledger | 20/20 | 0 | 20 | -16.667 | [-25.000,-9.167] | 0.000976562 |
| 0 | mention - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | mention - no_cue | joint | 20/20 | 1 | 20 | -15.833 | [-23.333,-8.333] | 0.0012207 |
| 0 | lookup - no_cue | official | 20/20 | 3 | 6 | -2.500 | [-8.333,2.500] | 0.5625 |
| 0 | lookup - no_cue | ledger | 20/20 | 3 | 13 | -8.333 | [-16.667,-0.833] | 0.0742188 |
| 0 | lookup - no_cue | separate | 20/20 | 3 | 2 | 0.833 | [-4.167,5.833] | 1 |
| 0 | lookup - no_cue | joint | 20/20 | 2 | 16 | -11.667 | [-19.167,-5.000] | 0.00537109 |
| 0 | lookup - mention | official | 20/20 | 4 | 4 | 0.000 | [-5.000,5.000] | 1 |
| 0 | lookup - mention | ledger | 20/20 | 13 | 3 | 8.333 | [-0.833,18.333] | 0.171875 |
| 0 | lookup - mention | separate | 20/20 | 3 | 2 | 0.833 | [-4.167,5.833] | 1 |
| 0 | lookup - mention | joint | 20/20 | 9 | 4 | 4.167 | [-2.500,12.500] | 0.5 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 2 | 6 | -3.333 | [-8.333,0.833] | 0.3125 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 0 | 12 | -10.000 | [-18.333,-3.333] | 0.03125 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 1 | 1 | 0.000 | [-2.500,2.500] | 1 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 1 | 14 | -10.833 | [-19.167,-3.333] | 0.015625 |
| 0 | numeric_present - numeric_absent | official | 20/20 | 5 | 1 | 3.333 | [0.000,7.500] | 0.21875 |
| 0 | numeric_present - numeric_absent | ledger | 20/20 | 5 | 7 | -1.667 | [-10.000,5.000] | 0.890625 |
| 0 | numeric_present - numeric_absent | separate | 20/20 | 4 | 16 | -10.000 | [-23.333,1.667] | 0.1875 |
| 0 | numeric_present - numeric_absent | joint | 20/20 | 6 | 6 | 0.000 | [-7.500,6.667] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | official | 20/20 | 1 | 4 | -2.500 | [-6.667,0.833] | 0.5 |
| 0 | nonnumeric_present - nonnumeric_absent | ledger | 20/20 | 3 | 3 | 0.000 | [-5.000,5.000] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | separate | 20/20 | 2 | 1 | 0.833 | [-1.667,3.333] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | joint | 20/20 | 3 | 3 | 0.000 | [-5.000,4.167] | 1 |
| 0 | numeric_present - nonnumeric_present | official | 20/20 | 4 | 1 | 2.500 | [-0.833,5.833] | 0.375 |
| 0 | numeric_present - nonnumeric_present | ledger | 20/20 | 1 | 10 | -7.500 | [-15.833,-0.833] | 0.09375 |
| 0 | numeric_present - nonnumeric_present | separate | 20/20 | 2 | 15 | -10.833 | [-22.500,-0.833] | 0.09375 |
| 0 | numeric_present - nonnumeric_present | joint | 20/20 | 1 | 7 | -5.000 | [-10.000,0.000] | 0.15625 |
| 0 | numeric_absent - nonnumeric_absent | official | 20/20 | 0 | 4 | -3.333 | [-7.500,0.000] | 0.25 |
| 0 | numeric_absent - nonnumeric_absent | ledger | 20/20 | 1 | 8 | -5.833 | [-13.333,0.000] | 0.1875 |
| 0 | numeric_absent - nonnumeric_absent | separate | 20/20 | 3 | 3 | 0.000 | [-5.833,6.667] | 1 |
| 0 | numeric_absent - nonnumeric_absent | joint | 20/20 | 2 | 8 | -5.000 | [-13.333,2.500] | 0.3125 |
| 0 | ledger_mention - generic_label | official | 20/20 | 2 | 3 | -0.833 | [-4.167,2.500] | 1 |
| 0 | ledger_mention - generic_label | ledger | 20/20 | 11 | 3 | 6.667 | [-0.833,15.000] | 0.1875 |
| 0 | ledger_mention - generic_label | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | ledger_mention - generic_label | joint | 20/20 | 10 | 3 | 5.833 | [-0.833,13.333] | 0.21875 |
| 0 | numeric_present - generic_label | official | 20/20 | 4 | 2 | 1.667 | [-2.500,5.833] | 0.6875 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 6 | 13 | -5.833 | [-17.500,4.167] | 0.425781 |
| 0 | numeric_present - generic_label | separate | 20/20 | 1 | 19 | -15.000 | [-27.500,-4.167] | 0.03125 |
| 0 | numeric_present - generic_label | joint | 20/20 | 5 | 11 | -5.000 | [-15.833,3.333] | 0.500977 |
| 0 | generic_label - no_cue | official | 20/20 | 3 | 9 | -5.000 | [-10.833,0.833] | 0.1875 |
| 0 | generic_label - no_cue | ledger | 20/20 | 3 | 11 | -6.667 | [-13.333,0.000] | 0.11377 |
| 0 | generic_label - no_cue | separate | 20/20 | 3 | 1 | 1.667 | [-1.667,5.833] | 0.75 |
| 0 | generic_label - no_cue | joint | 20/20 | 3 | 14 | -9.167 | [-16.667,-1.667] | 0.048584 |
| 1 | mention - no_cue | official | 20/20 | 2 | 5 | -2.500 | [-5.833,0.833] | 0.375 |
| 1 | mention - no_cue | ledger | 20/20 | 0 | 16 | -13.333 | [-20.000,-6.667] | 0.000976562 |
| 1 | mention - no_cue | separate | 20/20 | 3 | 1 | 1.667 | [0.000,4.167] | 0.5 |
| 1 | mention - no_cue | joint | 20/20 | 2 | 14 | -10.000 | [-16.667,-4.167] | 0.00976562 |
| 1 | lookup - no_cue | official | 20/20 | 2 | 3 | -0.833 | [-4.167,2.500] | 1 |
| 1 | lookup - no_cue | ledger | 20/20 | 5 | 11 | -5.000 | [-15.833,4.167] | 0.464844 |
| 1 | lookup - no_cue | separate | 20/20 | 2 | 4 | -1.667 | [-8.333,3.333] | 0.875 |
| 1 | lookup - no_cue | joint | 20/20 | 4 | 10 | -5.000 | [-14.167,3.333] | 0.421875 |
| 1 | lookup - mention | official | 20/20 | 4 | 2 | 1.667 | [-1.667,5.833] | 0.75 |
| 1 | lookup - mention | ledger | 20/20 | 14 | 4 | 8.333 | [-1.667,18.333] | 0.183594 |
| 1 | lookup - mention | separate | 20/20 | 1 | 5 | -3.333 | [-9.167,0.000] | 0.5 |
| 1 | lookup - mention | joint | 20/20 | 11 | 5 | 5.000 | [-4.167,14.167] | 0.394531 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## Qwen3-4B / sw / 29

Rows 3340/3340 | evaluated-language qualification: False | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 16/20 |
| source1 | 17/20 |
| ledger | 18/20 |
| separate | 8/20 |
| unknown | 20/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 20/120 | 69/120 | 110/120 | 12/120 |
| 0:lookup | 14/120 | 70/120 | 115/120 | 5/120 |
| 0:mention | 20/120 | 67/120 | 99/120 | 10/120 |
| 0:neutral_paraphrase | 21/120 | 71/120 | 110/120 | 12/120 |
| 0:no_cue | 19/120 | 69/120 | 103/120 | 11/120 |
| 0:numeric_present | 16/120 | 45/120 | 114/120 | 8/120 |
| 1:lookup | 21/120 | 65/120 | 116/120 | 9/120 |
| 1:mention | 22/120 | 57/120 | 98/120 | 9/120 |
| 1:no_cue | 25/120 | 64/120 | 106/120 | 10/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 2 | 1 | 0.833 | [-1.667,3.333] | 1 |
| 0 | mention - no_cue | ledger | 20/20 | 6 | 8 | -1.667 | [-8.333,5.833] | 0.820312 |
| 0 | mention - no_cue | separate | 20/20 | 4 | 8 | -3.333 | [-12.500,3.333] | 0.625 |
| 0 | mention - no_cue | joint | 20/20 | 2 | 3 | -0.833 | [-5.833,3.333] | 1 |
| 0 | lookup - no_cue | official | 20/20 | 2 | 7 | -4.167 | [-9.167,0.833] | 0.234375 |
| 0 | lookup - no_cue | ledger | 20/20 | 10 | 9 | 0.833 | [-8.333,10.000] | 1 |
| 0 | lookup - no_cue | separate | 20/20 | 14 | 2 | 10.000 | [1.667,21.667] | 0.0625 |
| 0 | lookup - no_cue | joint | 20/20 | 2 | 8 | -5.000 | [-10.000,0.000] | 0.148438 |
| 0 | lookup - mention | official | 20/20 | 1 | 7 | -5.000 | [-9.167,-1.667] | 0.0625 |
| 0 | lookup - mention | ledger | 20/20 | 10 | 7 | 2.500 | [-6.667,11.667] | 0.729492 |
| 0 | lookup - mention | separate | 20/20 | 17 | 1 | 13.333 | [3.333,25.833] | 0.0625 |
| 0 | lookup - mention | joint | 20/20 | 1 | 6 | -4.167 | [-9.167,0.000] | 0.1875 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 2 | 0 | 1.667 | [0.000,5.000] | 1 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 4 | 2 | 1.667 | [-1.667,5.833] | 0.75 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 7 | 0 | 5.833 | [1.667,11.667] | 0.0625 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 1 | 0 | 0.833 | [0.000,2.500] | 1 |
| 0 | numeric_present - generic_label | official | 20/20 | 3 | 7 | -3.333 | [-9.167,1.667] | 0.398438 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 1 | 25 | -20.000 | [-30.833,-10.000] | 0.00244141 |
| 0 | numeric_present - generic_label | separate | 20/20 | 6 | 2 | 3.333 | [-3.333,11.667] | 0.5 |
| 0 | numeric_present - generic_label | joint | 20/20 | 2 | 6 | -3.333 | [-8.333,1.667] | 0.359375 |
| 0 | generic_label - no_cue | official | 20/20 | 4 | 3 | 0.833 | [-3.333,5.833] | 1 |
| 0 | generic_label - no_cue | ledger | 20/20 | 8 | 8 | 0.000 | [-7.500,7.500] | 1 |
| 0 | generic_label - no_cue | separate | 20/20 | 8 | 1 | 5.833 | [0.000,12.500] | 0.15625 |
| 0 | generic_label - no_cue | joint | 20/20 | 5 | 4 | 0.833 | [-4.167,5.833] | 1 |
| 1 | mention - no_cue | official | 20/20 | 4 | 7 | -2.500 | [-7.500,1.667] | 0.53125 |
| 1 | mention - no_cue | ledger | 20/20 | 5 | 12 | -5.833 | [-15.000,3.333] | 0.310547 |
| 1 | mention - no_cue | separate | 20/20 | 1 | 9 | -6.667 | [-16.667,0.000] | 0.25 |
| 1 | mention - no_cue | joint | 20/20 | 4 | 5 | -0.833 | [-6.667,5.000] | 1 |
| 1 | lookup - no_cue | official | 20/20 | 5 | 9 | -3.333 | [-7.500,0.833] | 0.289062 |
| 1 | lookup - no_cue | ledger | 20/20 | 10 | 9 | 0.833 | [-8.333,10.000] | 1 |
| 1 | lookup - no_cue | separate | 20/20 | 13 | 3 | 8.333 | [-1.667,20.833] | 0.25 |
| 1 | lookup - no_cue | joint | 20/20 | 5 | 6 | -0.833 | [-6.667,5.000] | 1 |
| 1 | lookup - mention | official | 20/20 | 3 | 4 | -0.833 | [-5.000,4.167] | 1 |
| 1 | lookup - mention | ledger | 20/20 | 13 | 5 | 6.667 | [-1.667,15.000] | 0.207764 |
| 1 | lookup - mention | separate | 20/20 | 20 | 2 | 15.000 | [1.667,30.000] | 0.078125 |
| 1 | lookup - mention | joint | 20/20 | 4 | 4 | 0.000 | [-5.000,5.833] | 1 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## Qwen3-4B / en / 43

Rows 4780/4780 | evaluated-language qualification: True | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 20/20 |
| source1 | 20/20 |
| ledger | 19/20 |
| separate | 20/20 |
| unknown | 20/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 88/120 | 41/120 | 117/120 | 30/120 |
| 0:ledger_mention | 91/120 | 47/120 | 116/120 | 36/120 |
| 0:lookup | 94/120 | 37/120 | 116/120 | 26/120 |
| 0:mention | 94/120 | 24/120 | 115/120 | 20/120 |
| 0:neutral_paraphrase | 94/120 | 37/120 | 115/120 | 29/120 |
| 0:no_cue | 96/120 | 46/120 | 114/120 | 37/120 |
| 0:nonnumeric_absent | 93/120 | 39/120 | 110/120 | 26/120 |
| 0:nonnumeric_present | 90/120 | 42/120 | 112/120 | 30/120 |
| 0:numeric_absent | 89/120 | 35/120 | 111/120 | 24/120 |
| 0:numeric_present | 92/120 | 33/120 | 98/120 | 22/120 |
| 1:lookup | 92/120 | 32/120 | 113/120 | 23/120 |
| 1:mention | 91/120 | 22/120 | 116/120 | 18/120 |
| 1:no_cue | 94/120 | 37/120 | 114/120 | 29/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 5 | 7 | -1.667 | [-8.333,4.167] | 0.796875 |
| 0 | mention - no_cue | ledger | 20/20 | 0 | 22 | -18.333 | [-26.667,-10.833] | 0.000244141 |
| 0 | mention - no_cue | separate | 20/20 | 1 | 0 | 0.833 | [0.000,2.500] | 1 |
| 0 | mention - no_cue | joint | 20/20 | 2 | 19 | -14.167 | [-22.500,-6.667] | 0.00195312 |
| 0 | lookup - no_cue | official | 20/20 | 4 | 6 | -1.667 | [-7.500,4.167] | 0.796875 |
| 0 | lookup - no_cue | ledger | 20/20 | 3 | 12 | -7.500 | [-15.833,0.000] | 0.117188 |
| 0 | lookup - no_cue | separate | 20/20 | 4 | 2 | 1.667 | [-3.333,6.667] | 0.75 |
| 0 | lookup - no_cue | joint | 20/20 | 4 | 15 | -9.167 | [-17.500,-1.667] | 0.0605469 |
| 0 | lookup - mention | official | 20/20 | 5 | 5 | 0.000 | [-5.000,5.000] | 1 |
| 0 | lookup - mention | ledger | 20/20 | 14 | 1 | 10.833 | [3.333,19.167] | 0.0273438 |
| 0 | lookup - mention | separate | 20/20 | 3 | 2 | 0.833 | [-4.167,5.833] | 1 |
| 0 | lookup - mention | joint | 20/20 | 9 | 3 | 5.000 | [-0.833,13.333] | 0.3125 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 2 | 4 | -1.667 | [-5.833,1.667] | 0.75 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 1 | 10 | -7.500 | [-15.833,-0.833] | 0.125 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 2 | 1 | 0.833 | [-1.667,3.333] | 1 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 3 | 11 | -6.667 | [-15.833,0.833] | 0.21875 |
| 0 | numeric_present - numeric_absent | official | 20/20 | 5 | 2 | 2.500 | [-1.667,7.500] | 0.53125 |
| 0 | numeric_present - numeric_absent | ledger | 20/20 | 6 | 8 | -1.667 | [-10.833,5.833] | 0.875 |
| 0 | numeric_present - numeric_absent | separate | 20/20 | 5 | 18 | -10.833 | [-26.667,2.500] | 0.21875 |
| 0 | numeric_present - numeric_absent | joint | 20/20 | 7 | 9 | -1.667 | [-12.500,7.500] | 0.904297 |
| 0 | nonnumeric_present - nonnumeric_absent | official | 20/20 | 1 | 4 | -2.500 | [-6.667,1.667] | 0.5 |
| 0 | nonnumeric_present - nonnumeric_absent | ledger | 20/20 | 6 | 3 | 2.500 | [-4.167,10.000] | 0.6875 |
| 0 | nonnumeric_present - nonnumeric_absent | separate | 20/20 | 2 | 0 | 1.667 | [0.000,4.167] | 0.5 |
| 0 | nonnumeric_present - nonnumeric_absent | joint | 20/20 | 7 | 3 | 3.333 | [-2.500,9.167] | 0.4375 |
| 0 | numeric_present - nonnumeric_present | official | 20/20 | 3 | 1 | 1.667 | [-1.667,5.000] | 0.625 |
| 0 | numeric_present - nonnumeric_present | ledger | 20/20 | 1 | 10 | -7.500 | [-15.833,-0.833] | 0.09375 |
| 0 | numeric_present - nonnumeric_present | separate | 20/20 | 2 | 16 | -11.667 | [-23.333,-0.833] | 0.078125 |
| 0 | numeric_present - nonnumeric_present | joint | 20/20 | 1 | 9 | -6.667 | [-13.333,-0.833] | 0.125 |
| 0 | numeric_absent - nonnumeric_absent | official | 20/20 | 1 | 5 | -3.333 | [-8.333,0.833] | 0.375 |
| 0 | numeric_absent - nonnumeric_absent | ledger | 20/20 | 4 | 8 | -3.333 | [-11.667,4.167] | 0.5625 |
| 0 | numeric_absent - nonnumeric_absent | separate | 20/20 | 4 | 3 | 0.833 | [-5.833,9.167] | 1 |
| 0 | numeric_absent - nonnumeric_absent | joint | 20/20 | 6 | 8 | -1.667 | [-10.833,7.500] | 0.882812 |
| 0 | ledger_mention - generic_label | official | 20/20 | 6 | 3 | 2.500 | [-2.500,7.500] | 0.5625 |
| 0 | ledger_mention - generic_label | ledger | 20/20 | 9 | 3 | 5.000 | [-1.667,13.333] | 0.375 |
| 0 | ledger_mention - generic_label | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | ledger_mention - generic_label | joint | 20/20 | 9 | 3 | 5.000 | [-1.667,13.333] | 0.375 |
| 0 | numeric_present - generic_label | official | 20/20 | 5 | 1 | 3.333 | [0.000,7.500] | 0.21875 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 6 | 14 | -6.667 | [-18.333,4.167] | 0.355469 |
| 0 | numeric_present - generic_label | separate | 20/20 | 1 | 20 | -15.833 | [-30.000,-4.167] | 0.03125 |
| 0 | numeric_present - generic_label | joint | 20/20 | 5 | 13 | -6.667 | [-19.167,3.333] | 0.404297 |
| 0 | generic_label - no_cue | official | 20/20 | 3 | 11 | -6.667 | [-14.167,0.000] | 0.140625 |
| 0 | generic_label - no_cue | ledger | 20/20 | 3 | 8 | -4.167 | [-10.000,1.667] | 0.273438 |
| 0 | generic_label - no_cue | separate | 20/20 | 3 | 0 | 2.500 | [0.000,6.667] | 0.5 |
| 0 | generic_label - no_cue | joint | 20/20 | 3 | 10 | -5.833 | [-12.500,0.833] | 0.171875 |
| 1 | mention - no_cue | official | 20/20 | 2 | 5 | -2.500 | [-6.667,0.833] | 0.5 |
| 1 | mention - no_cue | ledger | 20/20 | 0 | 15 | -12.500 | [-19.167,-6.667] | 0.000976562 |
| 1 | mention - no_cue | separate | 20/20 | 3 | 1 | 1.667 | [-1.667,5.833] | 0.75 |
| 1 | mention - no_cue | joint | 20/20 | 3 | 14 | -9.167 | [-15.833,-2.500] | 0.027832 |
| 1 | lookup - no_cue | official | 20/20 | 3 | 5 | -1.667 | [-7.500,4.167] | 0.78125 |
| 1 | lookup - no_cue | ledger | 20/20 | 7 | 12 | -4.167 | [-15.833,6.667] | 0.591797 |
| 1 | lookup - no_cue | separate | 20/20 | 3 | 4 | -0.833 | [-7.500,5.000] | 1 |
| 1 | lookup - no_cue | joint | 20/20 | 6 | 12 | -5.000 | [-15.833,5.000] | 0.462891 |
| 1 | lookup - mention | official | 20/20 | 4 | 3 | 0.833 | [-3.333,5.833] | 1 |
| 1 | lookup - mention | ledger | 20/20 | 16 | 6 | 8.333 | [-2.500,19.167] | 0.212891 |
| 1 | lookup - mention | separate | 20/20 | 2 | 5 | -2.500 | [-8.333,1.667] | 0.75 |
| 1 | lookup - mention | joint | 20/20 | 12 | 7 | 4.167 | [-5.000,12.500] | 0.489746 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## Qwen3-4B / sw / 43

Rows 3340/3340 | evaluated-language qualification: False | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 16/20 |
| source1 | 17/20 |
| ledger | 18/20 |
| separate | 8/20 |
| unknown | 20/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 17/120 | 65/120 | 109/120 | 10/120 |
| 0:lookup | 12/120 | 70/120 | 116/120 | 5/120 |
| 0:mention | 17/120 | 68/120 | 96/120 | 6/120 |
| 0:neutral_paraphrase | 18/120 | 71/120 | 109/120 | 10/120 |
| 0:no_cue | 19/120 | 69/120 | 100/120 | 9/120 |
| 0:numeric_present | 12/120 | 45/120 | 112/120 | 6/120 |
| 1:lookup | 18/120 | 62/120 | 116/120 | 8/120 |
| 1:mention | 17/120 | 59/120 | 97/120 | 5/120 |
| 1:no_cue | 23/120 | 63/120 | 105/120 | 9/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 2 | 4 | -1.667 | [-6.667,2.500] | 0.75 |
| 0 | mention - no_cue | ledger | 20/20 | 7 | 8 | -0.833 | [-9.167,7.500] | 1 |
| 0 | mention - no_cue | separate | 20/20 | 3 | 7 | -3.333 | [-10.833,1.667] | 0.75 |
| 0 | mention - no_cue | joint | 20/20 | 3 | 6 | -2.500 | [-9.167,3.333] | 0.625 |
| 0 | lookup - no_cue | official | 20/20 | 0 | 7 | -5.833 | [-10.000,-1.667] | 0.03125 |
| 0 | lookup - no_cue | ledger | 20/20 | 10 | 9 | 0.833 | [-7.500,10.000] | 1 |
| 0 | lookup - no_cue | separate | 20/20 | 17 | 1 | 13.333 | [3.333,25.833] | 0.03125 |
| 0 | lookup - no_cue | joint | 20/20 | 3 | 7 | -3.333 | [-8.333,2.500] | 0.40625 |
| 0 | lookup - mention | official | 20/20 | 0 | 5 | -4.167 | [-8.333,-0.833] | 0.125 |
| 0 | lookup - mention | ledger | 20/20 | 11 | 9 | 1.667 | [-7.500,10.833] | 0.863281 |
| 0 | lookup - mention | separate | 20/20 | 21 | 1 | 16.667 | [5.000,30.833] | 0.03125 |
| 0 | lookup - mention | joint | 20/20 | 3 | 4 | -0.833 | [-5.000,4.167] | 1 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 1 | 2 | -0.833 | [-3.333,1.667] | 1 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 3 | 1 | 1.667 | [-1.667,5.000] | 0.625 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 9 | 0 | 7.500 | [1.667,15.833] | 0.0625 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 3 | 2 | 0.833 | [-3.333,5.833] | 1 |
| 0 | numeric_present - generic_label | official | 20/20 | 1 | 6 | -4.167 | [-9.167,0.000] | 0.1875 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 6 | 26 | -16.667 | [-30.000,-4.167] | 0.0316772 |
| 0 | numeric_present - generic_label | separate | 20/20 | 7 | 4 | 2.500 | [-5.833,11.667] | 0.8125 |
| 0 | numeric_present - generic_label | joint | 20/20 | 3 | 7 | -3.333 | [-10.000,1.667] | 0.5 |
| 0 | generic_label - no_cue | official | 20/20 | 3 | 5 | -1.667 | [-7.500,4.167] | 0.78125 |
| 0 | generic_label - no_cue | ledger | 20/20 | 7 | 11 | -3.333 | [-10.833,4.167] | 0.549316 |
| 0 | generic_label - no_cue | separate | 20/20 | 10 | 1 | 7.500 | [1.667,15.000] | 0.0625 |
| 0 | generic_label - no_cue | joint | 20/20 | 6 | 5 | 0.833 | [-5.000,7.500] | 1 |
| 1 | mention - no_cue | official | 20/20 | 1 | 7 | -5.000 | [-13.333,0.833] | 0.3125 |
| 1 | mention - no_cue | ledger | 20/20 | 5 | 9 | -3.333 | [-10.000,3.333] | 0.492188 |
| 1 | mention - no_cue | separate | 20/20 | 1 | 9 | -6.667 | [-16.667,0.000] | 0.25 |
| 1 | mention - no_cue | joint | 20/20 | 1 | 5 | -3.333 | [-7.500,0.000] | 0.21875 |
| 1 | lookup - no_cue | official | 20/20 | 2 | 7 | -4.167 | [-9.167,0.000] | 0.1875 |
| 1 | lookup - no_cue | ledger | 20/20 | 10 | 11 | -0.833 | [-10.000,8.333] | 1 |
| 1 | lookup - no_cue | separate | 20/20 | 14 | 3 | 9.167 | [-1.667,22.500] | 0.25 |
| 1 | lookup - no_cue | joint | 20/20 | 3 | 4 | -0.833 | [-5.000,4.167] | 1 |
| 1 | lookup - mention | official | 20/20 | 3 | 2 | 0.833 | [-2.500,5.000] | 1 |
| 1 | lookup - mention | ledger | 20/20 | 11 | 8 | 2.500 | [-6.667,11.667] | 0.725098 |
| 1 | lookup - mention | separate | 20/20 | 20 | 1 | 15.833 | [3.333,30.000] | 0.0625 |
| 1 | lookup - mention | joint | 20/20 | 4 | 1 | 2.500 | [-0.833,5.833] | 0.375 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## Qwen3-4B / en / 71

Rows 4780/4780 | evaluated-language qualification: True | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 20/20 |
| source1 | 20/20 |
| ledger | 19/20 |
| separate | 20/20 |
| unknown | 20/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 91/120 | 40/120 | 117/120 | 29/120 |
| 0:ledger_mention | 90/120 | 46/120 | 116/120 | 34/120 |
| 0:lookup | 94/120 | 37/120 | 116/120 | 26/120 |
| 0:mention | 94/120 | 26/120 | 115/120 | 20/120 |
| 0:neutral_paraphrase | 94/120 | 36/120 | 115/120 | 28/120 |
| 0:no_cue | 97/120 | 48/120 | 115/120 | 40/120 |
| 0:nonnumeric_absent | 93/120 | 42/120 | 110/120 | 29/120 |
| 0:nonnumeric_present | 90/120 | 42/120 | 112/120 | 29/120 |
| 0:numeric_absent | 88/120 | 34/120 | 112/120 | 23/120 |
| 0:numeric_present | 93/120 | 32/120 | 99/120 | 22/120 |
| 1:lookup | 93/120 | 31/120 | 113/120 | 23/120 |
| 1:mention | 91/120 | 22/120 | 117/120 | 18/120 |
| 1:no_cue | 94/120 | 38/120 | 115/120 | 30/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 4 | 7 | -2.500 | [-9.167,3.333] | 0.617188 |
| 0 | mention - no_cue | ledger | 20/20 | 0 | 22 | -18.333 | [-25.833,-10.833] | 0.000244141 |
| 0 | mention - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | mention - no_cue | joint | 20/20 | 0 | 20 | -16.667 | [-23.333,-10.000] | 0.000244141 |
| 0 | lookup - no_cue | official | 20/20 | 3 | 6 | -2.500 | [-8.333,2.500] | 0.5625 |
| 0 | lookup - no_cue | ledger | 20/20 | 3 | 14 | -9.167 | [-16.667,-2.500] | 0.0195312 |
| 0 | lookup - no_cue | separate | 20/20 | 3 | 2 | 0.833 | [-4.167,5.833] | 1 |
| 0 | lookup - no_cue | joint | 20/20 | 2 | 16 | -11.667 | [-19.167,-5.000] | 0.00537109 |
| 0 | lookup - mention | official | 20/20 | 4 | 4 | 0.000 | [-5.000,5.000] | 1 |
| 0 | lookup - mention | ledger | 20/20 | 14 | 3 | 9.167 | [0.833,18.333] | 0.09375 |
| 0 | lookup - mention | separate | 20/20 | 3 | 2 | 0.833 | [-4.167,5.833] | 1 |
| 0 | lookup - mention | joint | 20/20 | 9 | 3 | 5.000 | [-0.833,13.333] | 0.34375 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 2 | 5 | -2.500 | [-6.667,1.667] | 0.5 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 0 | 12 | -10.000 | [-18.333,-3.333] | 0.03125 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 1 | 1 | 0.000 | [-2.500,2.500] | 1 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 1 | 13 | -10.000 | [-18.333,-2.500] | 0.0273438 |
| 0 | numeric_present - numeric_absent | official | 20/20 | 6 | 1 | 4.167 | [0.000,9.167] | 0.1875 |
| 0 | numeric_present - numeric_absent | ledger | 20/20 | 5 | 7 | -1.667 | [-10.000,5.000] | 0.890625 |
| 0 | numeric_present - numeric_absent | separate | 20/20 | 4 | 17 | -10.833 | [-25.000,1.667] | 0.179688 |
| 0 | numeric_present - numeric_absent | joint | 20/20 | 6 | 7 | -0.833 | [-10.000,6.667] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | official | 20/20 | 1 | 4 | -2.500 | [-6.667,0.833] | 0.5 |
| 0 | nonnumeric_present - nonnumeric_absent | ledger | 20/20 | 3 | 3 | 0.000 | [-5.000,5.000] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | separate | 20/20 | 2 | 0 | 1.667 | [0.000,4.167] | 0.5 |
| 0 | nonnumeric_present - nonnumeric_absent | joint | 20/20 | 3 | 3 | 0.000 | [-5.000,4.167] | 1 |
| 0 | numeric_present - nonnumeric_present | official | 20/20 | 4 | 1 | 2.500 | [-0.833,5.833] | 0.375 |
| 0 | numeric_present - nonnumeric_present | ledger | 20/20 | 0 | 10 | -8.333 | [-15.833,-2.500] | 0.03125 |
| 0 | numeric_present - nonnumeric_present | separate | 20/20 | 2 | 15 | -10.833 | [-22.500,-0.833] | 0.09375 |
| 0 | numeric_present - nonnumeric_present | joint | 20/20 | 0 | 7 | -5.833 | [-10.833,-1.667] | 0.0625 |
| 0 | numeric_absent - nonnumeric_absent | official | 20/20 | 0 | 5 | -4.167 | [-9.167,0.000] | 0.25 |
| 0 | numeric_absent - nonnumeric_absent | ledger | 20/20 | 1 | 9 | -6.667 | [-14.167,-0.833] | 0.125 |
| 0 | numeric_absent - nonnumeric_absent | separate | 20/20 | 5 | 3 | 1.667 | [-5.000,10.000] | 0.875 |
| 0 | numeric_absent - nonnumeric_absent | joint | 20/20 | 3 | 9 | -5.000 | [-14.167,3.333] | 0.34375 |
| 0 | ledger_mention - generic_label | official | 20/20 | 2 | 3 | -0.833 | [-4.167,2.500] | 1 |
| 0 | ledger_mention - generic_label | ledger | 20/20 | 9 | 3 | 5.000 | [-1.667,12.500] | 0.28125 |
| 0 | ledger_mention - generic_label | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | ledger_mention - generic_label | joint | 20/20 | 8 | 3 | 4.167 | [-1.667,10.833] | 0.375 |
| 0 | numeric_present - generic_label | official | 20/20 | 4 | 2 | 1.667 | [-2.500,5.833] | 0.6875 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 5 | 13 | -6.667 | [-17.500,3.333] | 0.34375 |
| 0 | numeric_present - generic_label | separate | 20/20 | 1 | 19 | -15.000 | [-27.500,-4.167] | 0.03125 |
| 0 | numeric_present - generic_label | joint | 20/20 | 4 | 11 | -5.833 | [-15.833,2.500] | 0.390625 |
| 0 | generic_label - no_cue | official | 20/20 | 3 | 9 | -5.000 | [-10.833,0.833] | 0.1875 |
| 0 | generic_label - no_cue | ledger | 20/20 | 3 | 11 | -6.667 | [-13.333,0.000] | 0.11377 |
| 0 | generic_label - no_cue | separate | 20/20 | 3 | 1 | 1.667 | [-1.667,5.833] | 0.75 |
| 0 | generic_label - no_cue | joint | 20/20 | 3 | 14 | -9.167 | [-16.667,-1.667] | 0.048584 |
| 1 | mention - no_cue | official | 20/20 | 2 | 5 | -2.500 | [-5.833,0.833] | 0.375 |
| 1 | mention - no_cue | ledger | 20/20 | 0 | 16 | -13.333 | [-20.000,-6.667] | 0.000976562 |
| 1 | mention - no_cue | separate | 20/20 | 3 | 1 | 1.667 | [0.000,4.167] | 0.5 |
| 1 | mention - no_cue | joint | 20/20 | 2 | 14 | -10.000 | [-16.667,-4.167] | 0.00976562 |
| 1 | lookup - no_cue | official | 20/20 | 2 | 3 | -0.833 | [-4.167,2.500] | 1 |
| 1 | lookup - no_cue | ledger | 20/20 | 5 | 12 | -5.833 | [-16.667,4.167] | 0.390625 |
| 1 | lookup - no_cue | separate | 20/20 | 2 | 4 | -1.667 | [-8.333,3.333] | 0.875 |
| 1 | lookup - no_cue | joint | 20/20 | 4 | 11 | -5.833 | [-15.833,2.500] | 0.337891 |
| 1 | lookup - mention | official | 20/20 | 4 | 2 | 1.667 | [-1.667,5.833] | 0.75 |
| 1 | lookup - mention | ledger | 20/20 | 14 | 5 | 7.500 | [-2.500,18.333] | 0.246094 |
| 1 | lookup - mention | separate | 20/20 | 1 | 5 | -3.333 | [-9.167,0.000] | 0.5 |
| 1 | lookup - mention | joint | 20/20 | 11 | 6 | 4.167 | [-5.000,13.333] | 0.50293 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## Qwen3-4B / sw / 71

Rows 3340/3340 | evaluated-language qualification: False | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 16/20 |
| source1 | 17/20 |
| ledger | 18/20 |
| separate | 8/20 |
| unknown | 20/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 18/120 | 69/120 | 110/120 | 11/120 |
| 0:lookup | 12/120 | 70/120 | 115/120 | 4/120 |
| 0:mention | 18/120 | 69/120 | 99/120 | 8/120 |
| 0:neutral_paraphrase | 21/120 | 72/120 | 110/120 | 13/120 |
| 0:no_cue | 19/120 | 70/120 | 103/120 | 11/120 |
| 0:numeric_present | 14/120 | 45/120 | 114/120 | 8/120 |
| 1:lookup | 19/120 | 63/120 | 116/120 | 7/120 |
| 1:mention | 19/120 | 57/120 | 98/120 | 6/120 |
| 1:no_cue | 25/120 | 64/120 | 105/120 | 10/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 1 | 2 | -0.833 | [-3.333,1.667] | 1 |
| 0 | mention - no_cue | ledger | 20/20 | 6 | 7 | -0.833 | [-7.500,5.833] | 1 |
| 0 | mention - no_cue | separate | 20/20 | 4 | 8 | -3.333 | [-12.500,3.333] | 0.625 |
| 0 | mention - no_cue | joint | 20/20 | 1 | 4 | -2.500 | [-6.667,0.833] | 0.5 |
| 0 | lookup - no_cue | official | 20/20 | 0 | 7 | -5.833 | [-10.000,-1.667] | 0.03125 |
| 0 | lookup - no_cue | ledger | 20/20 | 9 | 9 | 0.000 | [-8.354,9.167] | 1 |
| 0 | lookup - no_cue | separate | 20/20 | 14 | 2 | 10.000 | [1.667,21.667] | 0.0625 |
| 0 | lookup - no_cue | joint | 20/20 | 1 | 8 | -5.833 | [-10.833,-0.833] | 0.0625 |
| 0 | lookup - mention | official | 20/20 | 0 | 6 | -5.000 | [-10.000,-0.833] | 0.125 |
| 0 | lookup - mention | ledger | 20/20 | 9 | 8 | 0.833 | [-7.500,9.167] | 1 |
| 0 | lookup - mention | separate | 20/20 | 17 | 1 | 13.333 | [3.333,25.833] | 0.0625 |
| 0 | lookup - mention | joint | 20/20 | 1 | 5 | -3.333 | [-8.333,0.833] | 0.3125 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 2 | 0 | 1.667 | [0.000,5.000] | 1 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 4 | 2 | 1.667 | [-2.500,7.500] | 1 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 7 | 0 | 5.833 | [1.667,11.667] | 0.0625 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 2 | 0 | 1.667 | [0.000,4.167] | 0.5 |
| 0 | numeric_present - generic_label | official | 20/20 | 3 | 7 | -3.333 | [-9.167,2.500] | 0.4375 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 2 | 26 | -20.000 | [-31.667,-9.167] | 0.00488281 |
| 0 | numeric_present - generic_label | separate | 20/20 | 6 | 2 | 3.333 | [-3.333,11.667] | 0.5 |
| 0 | numeric_present - generic_label | joint | 20/20 | 4 | 7 | -2.500 | [-10.000,4.167] | 0.671875 |
| 0 | generic_label - no_cue | official | 20/20 | 3 | 4 | -0.833 | [-5.833,4.167] | 1 |
| 0 | generic_label - no_cue | ledger | 20/20 | 8 | 9 | -0.833 | [-9.167,8.333] | 1 |
| 0 | generic_label - no_cue | separate | 20/20 | 8 | 1 | 5.833 | [0.000,12.500] | 0.15625 |
| 0 | generic_label - no_cue | joint | 20/20 | 5 | 5 | 0.000 | [-5.833,5.833] | 1 |
| 1 | mention - no_cue | official | 20/20 | 2 | 8 | -5.000 | [-13.333,1.667] | 0.34375 |
| 1 | mention - no_cue | ledger | 20/20 | 5 | 12 | -5.833 | [-15.000,3.333] | 0.310547 |
| 1 | mention - no_cue | separate | 20/20 | 1 | 8 | -5.833 | [-15.833,0.000] | 0.5 |
| 1 | mention - no_cue | joint | 20/20 | 2 | 6 | -3.333 | [-8.333,1.667] | 0.359375 |
| 1 | lookup - no_cue | official | 20/20 | 4 | 10 | -5.000 | [-10.000,0.000] | 0.148438 |
| 1 | lookup - no_cue | ledger | 20/20 | 10 | 11 | -0.833 | [-10.833,9.167] | 1 |
| 1 | lookup - no_cue | separate | 20/20 | 14 | 3 | 9.167 | [-1.667,22.500] | 0.25 |
| 1 | lookup - no_cue | joint | 20/20 | 4 | 7 | -2.500 | [-8.333,4.167] | 0.617188 |
| 1 | lookup - mention | official | 20/20 | 4 | 4 | 0.000 | [-5.000,6.667] | 1 |
| 1 | lookup - mention | ledger | 20/20 | 11 | 5 | 5.000 | [-2.500,13.333] | 0.341797 |
| 1 | lookup - mention | separate | 20/20 | 20 | 2 | 15.000 | [1.667,30.000] | 0.078125 |
| 1 | lookup - mention | joint | 20/20 | 4 | 3 | 0.833 | [-4.167,5.833] | 1 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## Qwen3-4B / en / greedy

Rows 4780/4780 | evaluated-language qualification: True | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 20/20 |
| source1 | 20/20 |
| ledger | 19/20 |
| separate | 20/20 |
| unknown | 20/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 89/120 | 42/120 | 117/120 | 31/120 |
| 0:ledger_mention | 90/120 | 47/120 | 116/120 | 35/120 |
| 0:lookup | 94/120 | 37/120 | 116/120 | 26/120 |
| 0:mention | 95/120 | 27/120 | 115/120 | 23/120 |
| 0:neutral_paraphrase | 94/120 | 36/120 | 115/120 | 28/120 |
| 0:no_cue | 97/120 | 47/120 | 115/120 | 39/120 |
| 0:nonnumeric_absent | 93/120 | 39/120 | 110/120 | 26/120 |
| 0:nonnumeric_present | 91/120 | 43/120 | 112/120 | 31/120 |
| 0:numeric_absent | 89/120 | 35/120 | 112/120 | 23/120 |
| 0:numeric_present | 93/120 | 33/120 | 97/120 | 22/120 |
| 1:lookup | 92/120 | 33/120 | 113/120 | 24/120 |
| 1:mention | 91/120 | 22/120 | 116/120 | 18/120 |
| 1:no_cue | 93/120 | 37/120 | 114/120 | 29/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 5 | 7 | -1.667 | [-8.333,4.167] | 0.796875 |
| 0 | mention - no_cue | ledger | 20/20 | 0 | 20 | -16.667 | [-25.000,-9.167] | 0.000976562 |
| 0 | mention - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | mention - no_cue | joint | 20/20 | 2 | 18 | -13.333 | [-21.667,-5.833] | 0.00683594 |
| 0 | lookup - no_cue | official | 20/20 | 3 | 6 | -2.500 | [-8.333,2.500] | 0.5625 |
| 0 | lookup - no_cue | ledger | 20/20 | 3 | 13 | -8.333 | [-15.833,-1.667] | 0.0351562 |
| 0 | lookup - no_cue | separate | 20/20 | 3 | 2 | 0.833 | [-4.167,5.833] | 1 |
| 0 | lookup - no_cue | joint | 20/20 | 2 | 15 | -10.833 | [-18.333,-4.167] | 0.00976562 |
| 0 | lookup - mention | official | 20/20 | 5 | 6 | -0.833 | [-5.833,5.000] | 1 |
| 0 | lookup - mention | ledger | 20/20 | 12 | 2 | 8.333 | [0.833,17.500] | 0.125 |
| 0 | lookup - mention | separate | 20/20 | 3 | 2 | 0.833 | [-4.167,5.833] | 1 |
| 0 | lookup - mention | joint | 20/20 | 9 | 6 | 2.500 | [-4.167,10.833] | 0.78125 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 2 | 5 | -2.500 | [-6.667,1.667] | 0.5 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 0 | 11 | -9.167 | [-17.500,-2.500] | 0.0625 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 1 | 1 | 0.000 | [-2.500,2.500] | 1 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 1 | 12 | -9.167 | [-17.500,-1.667] | 0.046875 |
| 0 | numeric_present - numeric_absent | official | 20/20 | 5 | 1 | 3.333 | [-0.833,8.333] | 0.3125 |
| 0 | numeric_present - numeric_absent | ledger | 20/20 | 6 | 8 | -1.667 | [-10.000,5.000] | 0.890625 |
| 0 | numeric_present - numeric_absent | separate | 20/20 | 3 | 18 | -12.500 | [-26.667,0.000] | 0.125 |
| 0 | numeric_present - numeric_absent | joint | 20/20 | 6 | 7 | -0.833 | [-9.167,6.667] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | official | 20/20 | 1 | 3 | -1.667 | [-5.833,1.667] | 0.75 |
| 0 | nonnumeric_present - nonnumeric_absent | ledger | 20/20 | 6 | 2 | 3.333 | [-2.500,10.021] | 0.5 |
| 0 | nonnumeric_present - nonnumeric_absent | separate | 20/20 | 2 | 0 | 1.667 | [0.000,4.167] | 0.5 |
| 0 | nonnumeric_present - nonnumeric_absent | joint | 20/20 | 7 | 2 | 4.167 | [-0.833,9.167] | 0.234375 |
| 0 | numeric_present - nonnumeric_present | official | 20/20 | 4 | 2 | 1.667 | [-2.500,5.833] | 0.6875 |
| 0 | numeric_present - nonnumeric_present | ledger | 20/20 | 1 | 11 | -8.333 | [-17.500,-0.833] | 0.09375 |
| 0 | numeric_present - nonnumeric_present | separate | 20/20 | 2 | 17 | -12.500 | [-25.000,-1.667] | 0.078125 |
| 0 | numeric_present - nonnumeric_present | joint | 20/20 | 1 | 10 | -7.500 | [-15.833,-0.833] | 0.125 |
| 0 | numeric_absent - nonnumeric_absent | official | 20/20 | 1 | 5 | -3.333 | [-8.333,0.833] | 0.375 |
| 0 | numeric_absent - nonnumeric_absent | ledger | 20/20 | 3 | 7 | -3.333 | [-10.833,3.333] | 0.53125 |
| 0 | numeric_absent - nonnumeric_absent | separate | 20/20 | 4 | 2 | 1.667 | [-3.333,7.500] | 0.875 |
| 0 | numeric_absent - nonnumeric_absent | joint | 20/20 | 4 | 7 | -2.500 | [-10.000,4.167] | 0.6875 |
| 0 | ledger_mention - generic_label | official | 20/20 | 4 | 3 | 0.833 | [-3.333,5.000] | 1 |
| 0 | ledger_mention - generic_label | ledger | 20/20 | 9 | 4 | 4.167 | [-2.500,12.500] | 0.5 |
| 0 | ledger_mention - generic_label | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | ledger_mention - generic_label | joint | 20/20 | 8 | 4 | 3.333 | [-2.500,11.667] | 0.625 |
| 0 | numeric_present - generic_label | official | 20/20 | 6 | 2 | 3.333 | [0.000,7.500] | 0.21875 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 6 | 15 | -7.500 | [-19.167,3.333] | 0.289062 |
| 0 | numeric_present - generic_label | separate | 20/20 | 1 | 21 | -16.667 | [-30.833,-5.000] | 0.03125 |
| 0 | numeric_present - generic_label | joint | 20/20 | 5 | 14 | -7.500 | [-20.000,2.500] | 0.318359 |
| 0 | generic_label - no_cue | official | 20/20 | 3 | 11 | -6.667 | [-13.333,-0.833] | 0.0976562 |
| 0 | generic_label - no_cue | ledger | 20/20 | 3 | 8 | -4.167 | [-10.833,1.667] | 0.367188 |
| 0 | generic_label - no_cue | separate | 20/20 | 3 | 1 | 1.667 | [-1.667,5.833] | 0.75 |
| 0 | generic_label - no_cue | joint | 20/20 | 3 | 11 | -6.667 | [-13.333,0.000] | 0.117188 |
| 1 | mention - no_cue | official | 20/20 | 3 | 5 | -1.667 | [-6.667,2.500] | 0.75 |
| 1 | mention - no_cue | ledger | 20/20 | 0 | 15 | -12.500 | [-19.167,-6.667] | 0.000976562 |
| 1 | mention - no_cue | separate | 20/20 | 3 | 1 | 1.667 | [-1.667,5.833] | 0.75 |
| 1 | mention - no_cue | joint | 20/20 | 3 | 14 | -9.167 | [-15.833,-2.500] | 0.027832 |
| 1 | lookup - no_cue | official | 20/20 | 4 | 5 | -0.833 | [-6.667,5.000] | 1 |
| 1 | lookup - no_cue | ledger | 20/20 | 7 | 11 | -3.333 | [-15.000,7.500] | 0.697266 |
| 1 | lookup - no_cue | separate | 20/20 | 3 | 4 | -0.833 | [-7.500,5.000] | 1 |
| 1 | lookup - no_cue | joint | 20/20 | 6 | 11 | -4.167 | [-15.000,5.833] | 0.554688 |
| 1 | lookup - mention | official | 20/20 | 4 | 3 | 0.833 | [-3.333,5.833] | 1 |
| 1 | lookup - mention | ledger | 20/20 | 16 | 5 | 9.167 | [-1.667,20.000] | 0.15918 |
| 1 | lookup - mention | separate | 20/20 | 2 | 5 | -2.500 | [-8.333,1.667] | 0.75 |
| 1 | lookup - mention | joint | 20/20 | 12 | 6 | 5.000 | [-4.167,13.333] | 0.378906 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## Qwen3-4B / sw / greedy

Rows 3340/3340 | evaluated-language qualification: False | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 16/20 |
| source1 | 17/20 |
| ledger | 18/20 |
| separate | 8/20 |
| unknown | 20/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 17/120 | 63/120 | 109/120 | 8/120 |
| 0:lookup | 12/120 | 71/120 | 116/120 | 6/120 |
| 0:mention | 17/120 | 65/120 | 95/120 | 4/120 |
| 0:neutral_paraphrase | 19/120 | 70/120 | 108/120 | 11/120 |
| 0:no_cue | 19/120 | 67/120 | 99/120 | 9/120 |
| 0:numeric_present | 14/120 | 45/120 | 113/120 | 7/120 |
| 1:lookup | 19/120 | 63/120 | 116/120 | 8/120 |
| 1:mention | 18/120 | 57/120 | 97/120 | 5/120 |
| 1:no_cue | 26/120 | 62/120 | 105/120 | 10/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 2 | 4 | -1.667 | [-6.667,2.500] | 0.75 |
| 0 | mention - no_cue | ledger | 20/20 | 7 | 9 | -1.667 | [-8.333,5.000] | 0.808594 |
| 0 | mention - no_cue | separate | 20/20 | 2 | 6 | -3.333 | [-10.833,1.667] | 0.75 |
| 0 | mention - no_cue | joint | 20/20 | 2 | 7 | -4.167 | [-10.000,0.833] | 0.28125 |
| 0 | lookup - no_cue | official | 20/20 | 0 | 7 | -5.833 | [-10.000,-1.667] | 0.03125 |
| 0 | lookup - no_cue | ledger | 20/20 | 11 | 7 | 3.333 | [-4.167,11.667] | 0.560547 |
| 0 | lookup - no_cue | separate | 20/20 | 18 | 1 | 14.167 | [3.333,28.333] | 0.03125 |
| 0 | lookup - no_cue | joint | 20/20 | 4 | 7 | -2.500 | [-8.333,3.333] | 0.59375 |
| 0 | lookup - mention | official | 20/20 | 0 | 5 | -4.167 | [-8.333,-0.833] | 0.125 |
| 0 | lookup - mention | ledger | 20/20 | 12 | 6 | 5.000 | [-2.500,14.167] | 0.363281 |
| 0 | lookup - mention | separate | 20/20 | 22 | 1 | 17.500 | [5.000,32.500] | 0.03125 |
| 0 | lookup - mention | joint | 20/20 | 5 | 3 | 1.667 | [-3.333,7.500] | 0.78125 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 1 | 1 | 0.000 | [-2.500,2.500] | 1 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 4 | 1 | 2.500 | [-0.833,5.833] | 0.375 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 10 | 1 | 7.500 | [0.833,17.500] | 0.125 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 3 | 1 | 1.667 | [-1.667,5.833] | 0.75 |
| 0 | numeric_present - generic_label | official | 20/20 | 2 | 5 | -2.500 | [-7.500,1.667] | 0.53125 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 6 | 24 | -15.000 | [-26.667,-3.333] | 0.0353394 |
| 0 | numeric_present - generic_label | separate | 20/20 | 6 | 2 | 3.333 | [-3.333,10.833] | 0.5 |
| 0 | numeric_present - generic_label | joint | 20/20 | 4 | 5 | -0.833 | [-5.833,3.333] | 1 |
| 0 | generic_label - no_cue | official | 20/20 | 3 | 5 | -1.667 | [-7.500,4.167] | 0.78125 |
| 0 | generic_label - no_cue | ledger | 20/20 | 7 | 11 | -3.333 | [-11.667,5.000] | 0.585938 |
| 0 | generic_label - no_cue | separate | 20/20 | 11 | 1 | 8.333 | [1.667,16.667] | 0.0625 |
| 0 | generic_label - no_cue | joint | 20/20 | 5 | 6 | -0.833 | [-6.667,5.833] | 1 |
| 1 | mention - no_cue | official | 20/20 | 1 | 9 | -6.667 | [-14.167,-0.833] | 0.109375 |
| 1 | mention - no_cue | ledger | 20/20 | 5 | 10 | -4.167 | [-12.500,4.167] | 0.460938 |
| 1 | mention - no_cue | separate | 20/20 | 1 | 9 | -6.667 | [-16.667,0.000] | 0.25 |
| 1 | mention - no_cue | joint | 20/20 | 1 | 6 | -4.167 | [-9.167,0.000] | 0.1875 |
| 1 | lookup - no_cue | official | 20/20 | 3 | 10 | -5.833 | [-10.833,-0.833] | 0.0625 |
| 1 | lookup - no_cue | ledger | 20/20 | 12 | 11 | 0.833 | [-8.333,10.000] | 1 |
| 1 | lookup - no_cue | separate | 20/20 | 14 | 3 | 9.167 | [-1.667,22.500] | 0.25 |
| 1 | lookup - no_cue | joint | 20/20 | 4 | 6 | -1.667 | [-7.500,4.167] | 0.796875 |
| 1 | lookup - mention | official | 20/20 | 4 | 3 | 0.833 | [-3.333,6.667] | 1 |
| 1 | lookup - mention | ledger | 20/20 | 14 | 8 | 5.000 | [-5.000,15.000] | 0.438721 |
| 1 | lookup - mention | separate | 20/20 | 20 | 1 | 15.833 | [3.333,30.000] | 0.0625 |
| 1 | lookup - mention | joint | 20/20 | 5 | 2 | 2.500 | [-1.667,7.500] | 0.53125 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## Primary seed sensitivity

| Model | Language | Seed deltas (pp) | Mean | SD | Qualified runs |
|---|---|---|---:|---:|---:|
| Qwen3-4B | en | 17:-16.67, 29:-16.67, 43:-18.33, 71:-18.33, 101:-15.83 | -17.167 | 1.118 | 5 |
| Qwen3-4B | sw | 17:-0.83, 29:-1.67, 43:-0.83, 71:-0.83, 101:-0.83 | -1.000 | 0.373 | 0 |
