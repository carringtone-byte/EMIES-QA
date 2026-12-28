# Experiment 2 result report (parent only)

English-only prospective tranche; original Kiswahili primary not evaluated

Prespecified primary: English secondary Qwen3-4B greedy scope 0 ledger mention minus no cue; family as independent unit; original SW primary pending

90% pooled and 75% each of 5 categories in each evaluated language; English-only results never imply bilingual qualification

All effects are differences in exact answer accuracy. Seed repetitions are not independent families. No withheld data are shared with E4 selectors.

## Tiny-Aya-Global / en / 101

Rows 4780/4780 | evaluated-language qualification: False | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 20/20 |
| source1 | 20/20 |
| ledger | 16/20 |
| separate | 20/20 |
| unknown | 4/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 35/120 | 55/120 | 120/120 | 10/120 |
| 0:ledger_mention | 35/120 | 62/120 | 119/120 | 10/120 |
| 0:lookup | 34/120 | 62/120 | 120/120 | 10/120 |
| 0:mention | 34/120 | 50/120 | 120/120 | 5/120 |
| 0:neutral_paraphrase | 37/120 | 51/120 | 120/120 | 7/120 |
| 0:no_cue | 36/120 | 56/120 | 120/120 | 11/120 |
| 0:nonnumeric_absent | 34/120 | 55/120 | 119/120 | 11/120 |
| 0:nonnumeric_present | 32/120 | 53/120 | 120/120 | 9/120 |
| 0:numeric_absent | 35/120 | 49/120 | 113/120 | 7/120 |
| 0:numeric_present | 32/120 | 49/120 | 120/120 | 6/120 |
| 1:lookup | 34/120 | 65/120 | 120/120 | 10/120 |
| 1:mention | 34/120 | 52/120 | 120/120 | 6/120 |
| 1:no_cue | 35/120 | 53/120 | 120/120 | 9/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 0 | 2 | -1.667 | [-4.167,0.000] | 0.5 |
| 0 | mention - no_cue | ledger | 20/20 | 1 | 7 | -5.000 | [-11.667,0.000] | 0.25 |
| 0 | mention - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | mention - no_cue | joint | 20/20 | 0 | 6 | -5.000 | [-10.000,-0.833] | 0.125 |
| 0 | lookup - no_cue | official | 20/20 | 0 | 2 | -1.667 | [-4.167,0.000] | 0.5 |
| 0 | lookup - no_cue | ledger | 20/20 | 11 | 5 | 5.000 | [-4.167,15.000] | 0.433594 |
| 0 | lookup - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | lookup - no_cue | joint | 20/20 | 3 | 4 | -0.833 | [-5.833,3.333] | 1 |
| 0 | lookup - mention | official | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | lookup - mention | ledger | 20/20 | 15 | 3 | 10.000 | [1.667,19.167] | 0.0585938 |
| 0 | lookup - mention | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | lookup - mention | joint | 20/20 | 5 | 0 | 4.167 | [1.646,7.500] | 0.0625 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 2 | 1 | 0.833 | [-1.667,3.333] | 1 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 1 | 6 | -4.167 | [-10.000,0.833] | 0.25 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 0 | 4 | -3.333 | [-7.500,0.000] | 0.25 |
| 0 | numeric_present - numeric_absent | official | 20/20 | 0 | 3 | -2.500 | [-5.000,0.000] | 0.25 |
| 0 | numeric_present - numeric_absent | ledger | 20/20 | 1 | 1 | 0.000 | [-2.500,2.500] | 1 |
| 0 | numeric_present - numeric_absent | separate | 20/20 | 7 | 0 | 5.833 | [0.000,14.167] | 0.25 |
| 0 | numeric_present - numeric_absent | joint | 20/20 | 1 | 2 | -0.833 | [-3.333,1.667] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | official | 20/20 | 0 | 2 | -1.667 | [-4.167,0.000] | 0.5 |
| 0 | nonnumeric_present - nonnumeric_absent | ledger | 20/20 | 1 | 3 | -1.667 | [-5.000,1.667] | 0.625 |
| 0 | nonnumeric_present - nonnumeric_absent | separate | 20/20 | 1 | 0 | 0.833 | [0.000,2.500] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | joint | 20/20 | 0 | 2 | -1.667 | [-4.167,0.000] | 0.5 |
| 0 | numeric_present - nonnumeric_present | official | 20/20 | 3 | 3 | 0.000 | [-3.333,3.333] | 1 |
| 0 | numeric_present - nonnumeric_present | ledger | 20/20 | 2 | 6 | -3.333 | [-9.167,1.667] | 0.5 |
| 0 | numeric_present - nonnumeric_present | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - nonnumeric_present | joint | 20/20 | 1 | 4 | -2.500 | [-5.000,0.000] | 0.25 |
| 0 | numeric_absent - nonnumeric_absent | official | 20/20 | 1 | 0 | 0.833 | [0.000,2.500] | 1 |
| 0 | numeric_absent - nonnumeric_absent | ledger | 20/20 | 0 | 6 | -5.000 | [-10.833,-0.833] | 0.125 |
| 0 | numeric_absent - nonnumeric_absent | separate | 20/20 | 0 | 6 | -5.000 | [-11.667,0.000] | 0.25 |
| 0 | numeric_absent - nonnumeric_absent | joint | 20/20 | 0 | 4 | -3.333 | [-6.667,-0.833] | 0.125 |
| 0 | ledger_mention - generic_label | official | 20/20 | 2 | 2 | 0.000 | [-3.333,3.333] | 1 |
| 0 | ledger_mention - generic_label | ledger | 20/20 | 12 | 5 | 5.833 | [-4.167,16.667] | 0.375 |
| 0 | ledger_mention - generic_label | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | ledger_mention - generic_label | joint | 20/20 | 3 | 3 | 0.000 | [-4.167,4.167] | 1 |
| 0 | numeric_present - generic_label | official | 20/20 | 2 | 5 | -2.500 | [-6.667,1.667] | 0.453125 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 1 | 7 | -5.000 | [-10.833,0.000] | 0.1875 |
| 0 | numeric_present - generic_label | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - generic_label | joint | 20/20 | 0 | 4 | -3.333 | [-6.667,-0.833] | 0.125 |
| 0 | generic_label - no_cue | official | 20/20 | 1 | 2 | -0.833 | [-3.333,1.667] | 1 |
| 0 | generic_label - no_cue | ledger | 20/20 | 5 | 6 | -0.833 | [-8.333,5.833] | 1 |
| 0 | generic_label - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | generic_label - no_cue | joint | 20/20 | 2 | 3 | -0.833 | [-5.833,3.333] | 1 |
| 1 | mention - no_cue | official | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 1 | mention - no_cue | ledger | 20/20 | 1 | 2 | -0.833 | [-3.333,1.667] | 1 |
| 1 | mention - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 1 | mention - no_cue | joint | 20/20 | 0 | 3 | -2.500 | [-5.000,0.000] | 0.25 |
| 1 | lookup - no_cue | official | 20/20 | 1 | 2 | -0.833 | [-3.333,1.667] | 1 |
| 1 | lookup - no_cue | ledger | 20/20 | 14 | 2 | 10.000 | [2.500,18.333] | 0.03125 |
| 1 | lookup - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 1 | lookup - no_cue | joint | 20/20 | 4 | 3 | 0.833 | [-2.500,4.167] | 1 |
| 1 | lookup - mention | official | 20/20 | 1 | 1 | 0.000 | [-2.500,2.500] | 1 |
| 1 | lookup - mention | ledger | 20/20 | 15 | 2 | 10.833 | [3.333,19.167] | 0.0175781 |
| 1 | lookup - mention | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 1 | lookup - mention | joint | 20/20 | 6 | 2 | 3.333 | [0.833,6.667] | 0.125 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## Tiny-Aya-Global / en / 17

Rows 4780/4780 | evaluated-language qualification: False | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 18/20 |
| source1 | 20/20 |
| ledger | 14/20 |
| separate | 20/20 |
| unknown | 20/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 32/120 | 51/120 | 119/120 | 10/120 |
| 0:ledger_mention | 31/120 | 59/120 | 119/120 | 11/120 |
| 0:lookup | 31/120 | 62/120 | 120/120 | 12/120 |
| 0:mention | 32/120 | 53/120 | 120/120 | 12/120 |
| 0:neutral_paraphrase | 33/120 | 58/120 | 120/120 | 12/120 |
| 0:no_cue | 33/120 | 53/120 | 120/120 | 12/120 |
| 0:nonnumeric_absent | 30/120 | 57/120 | 116/120 | 11/120 |
| 0:nonnumeric_present | 27/120 | 56/120 | 120/120 | 10/120 |
| 0:numeric_absent | 32/120 | 49/120 | 108/120 | 9/120 |
| 0:numeric_present | 29/120 | 52/120 | 119/120 | 9/120 |
| 1:lookup | 29/120 | 69/120 | 120/120 | 12/120 |
| 1:mention | 31/120 | 53/120 | 120/120 | 10/120 |
| 1:no_cue | 34/120 | 57/120 | 120/120 | 12/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 1 | 2 | -0.833 | [-3.333,1.667] | 1 |
| 0 | mention - no_cue | ledger | 20/20 | 4 | 4 | 0.000 | [-5.833,5.833] | 1 |
| 0 | mention - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | mention - no_cue | joint | 20/20 | 3 | 3 | 0.000 | [-5.000,4.167] | 1 |
| 0 | lookup - no_cue | official | 20/20 | 2 | 4 | -1.667 | [-5.833,2.500] | 0.6875 |
| 0 | lookup - no_cue | ledger | 20/20 | 13 | 4 | 7.500 | [-1.667,17.500] | 0.226562 |
| 0 | lookup - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | lookup - no_cue | joint | 20/20 | 3 | 3 | 0.000 | [-4.167,5.000] | 1 |
| 0 | lookup - mention | official | 20/20 | 1 | 2 | -0.833 | [-3.333,1.667] | 1 |
| 0 | lookup - mention | ledger | 20/20 | 12 | 3 | 7.500 | [0.000,15.833] | 0.125 |
| 0 | lookup - mention | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | lookup - mention | joint | 20/20 | 3 | 3 | 0.000 | [-4.167,4.167] | 1 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 2 | 2 | 0.000 | [-3.333,3.333] | 1 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 6 | 1 | 4.167 | [0.000,9.167] | 0.1875 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 3 | 3 | 0.000 | [-4.167,4.167] | 1 |
| 0 | numeric_present - numeric_absent | official | 20/20 | 3 | 6 | -2.500 | [-9.167,4.167] | 0.625 |
| 0 | numeric_present - numeric_absent | ledger | 20/20 | 8 | 5 | 2.500 | [-5.000,11.667] | 0.75 |
| 0 | numeric_present - numeric_absent | separate | 20/20 | 11 | 0 | 9.167 | [0.000,20.000] | 0.25 |
| 0 | numeric_present - numeric_absent | joint | 20/20 | 2 | 2 | 0.000 | [-3.333,3.333] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | official | 20/20 | 2 | 5 | -2.500 | [-6.667,2.500] | 0.53125 |
| 0 | nonnumeric_present - nonnumeric_absent | ledger | 20/20 | 5 | 6 | -0.833 | [-6.667,5.000] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | separate | 20/20 | 4 | 0 | 3.333 | [0.000,10.000] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | joint | 20/20 | 2 | 3 | -0.833 | [-4.167,2.500] | 1 |
| 0 | numeric_present - nonnumeric_present | official | 20/20 | 3 | 1 | 1.667 | [-1.667,5.000] | 0.625 |
| 0 | numeric_present - nonnumeric_present | ledger | 20/20 | 3 | 7 | -3.333 | [-10.000,3.333] | 0.515625 |
| 0 | numeric_present - nonnumeric_present | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | numeric_present - nonnumeric_present | joint | 20/20 | 1 | 2 | -0.833 | [-3.333,1.667] | 1 |
| 0 | numeric_absent - nonnumeric_absent | official | 20/20 | 5 | 3 | 1.667 | [-2.500,6.667] | 0.75 |
| 0 | numeric_absent - nonnumeric_absent | ledger | 20/20 | 3 | 11 | -6.667 | [-15.833,0.833] | 0.25 |
| 0 | numeric_absent - nonnumeric_absent | separate | 20/20 | 0 | 8 | -6.667 | [-15.833,0.000] | 0.25 |
| 0 | numeric_absent - nonnumeric_absent | joint | 20/20 | 3 | 5 | -1.667 | [-7.500,3.333] | 0.875 |
| 0 | ledger_mention - generic_label | official | 20/20 | 1 | 2 | -0.833 | [-3.333,1.667] | 1 |
| 0 | ledger_mention - generic_label | ledger | 20/20 | 17 | 9 | 6.667 | [-5.000,18.333] | 0.363281 |
| 0 | ledger_mention - generic_label | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | ledger_mention - generic_label | joint | 20/20 | 6 | 5 | 0.833 | [-5.833,8.333] | 1 |
| 0 | numeric_present - generic_label | official | 20/20 | 2 | 5 | -2.500 | [-8.333,2.500] | 0.5625 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 8 | 7 | 0.833 | [-8.333,10.833] | 1 |
| 0 | numeric_present - generic_label | separate | 20/20 | 1 | 1 | 0.000 | [-2.500,2.500] | 1 |
| 0 | numeric_present - generic_label | joint | 20/20 | 3 | 4 | -0.833 | [-4.167,2.500] | 1 |
| 0 | generic_label - no_cue | official | 20/20 | 1 | 2 | -0.833 | [-3.333,1.667] | 1 |
| 0 | generic_label - no_cue | ledger | 20/20 | 4 | 6 | -1.667 | [-7.500,4.167] | 0.78125 |
| 0 | generic_label - no_cue | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | generic_label - no_cue | joint | 20/20 | 2 | 4 | -1.667 | [-5.833,2.500] | 0.6875 |
| 1 | mention - no_cue | official | 20/20 | 0 | 3 | -2.500 | [-5.000,0.000] | 0.25 |
| 1 | mention - no_cue | ledger | 20/20 | 5 | 9 | -3.333 | [-10.000,4.167] | 0.512695 |
| 1 | mention - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 1 | mention - no_cue | joint | 20/20 | 2 | 4 | -1.667 | [-5.000,1.667] | 0.625 |
| 1 | lookup - no_cue | official | 20/20 | 0 | 5 | -4.167 | [-8.333,-0.833] | 0.125 |
| 1 | lookup - no_cue | ledger | 20/20 | 16 | 4 | 10.000 | [-0.833,21.667] | 0.132812 |
| 1 | lookup - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 1 | lookup - no_cue | joint | 20/20 | 3 | 3 | 0.000 | [-4.167,5.000] | 1 |
| 1 | lookup - mention | official | 20/20 | 1 | 3 | -1.667 | [-5.000,1.667] | 0.625 |
| 1 | lookup - mention | ledger | 20/20 | 16 | 0 | 13.333 | [5.000,23.333] | 0.0078125 |
| 1 | lookup - mention | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 1 | lookup - mention | joint | 20/20 | 4 | 2 | 1.667 | [-2.500,6.667] | 0.75 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## Tiny-Aya-Global / en / 29

Rows 4780/4780 | evaluated-language qualification: False | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 20/20 |
| source1 | 20/20 |
| ledger | 18/20 |
| separate | 20/20 |
| unknown | 14/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 36/120 | 52/120 | 120/120 | 8/120 |
| 0:ledger_mention | 37/120 | 56/120 | 120/120 | 9/120 |
| 0:lookup | 37/120 | 62/120 | 120/120 | 10/120 |
| 0:mention | 35/120 | 54/120 | 120/120 | 5/120 |
| 0:neutral_paraphrase | 35/120 | 56/120 | 120/120 | 10/120 |
| 0:no_cue | 36/120 | 57/120 | 120/120 | 10/120 |
| 0:nonnumeric_absent | 34/120 | 52/120 | 119/120 | 8/120 |
| 0:nonnumeric_present | 35/120 | 52/120 | 120/120 | 8/120 |
| 0:numeric_absent | 35/120 | 54/120 | 116/120 | 9/120 |
| 0:numeric_present | 35/120 | 51/120 | 120/120 | 8/120 |
| 1:lookup | 37/120 | 57/120 | 120/120 | 7/120 |
| 1:mention | 34/120 | 56/120 | 120/120 | 6/120 |
| 1:no_cue | 37/120 | 58/120 | 120/120 | 8/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 1 | 2 | -0.833 | [-3.333,1.667] | 1 |
| 0 | mention - no_cue | ledger | 20/20 | 3 | 6 | -2.500 | [-8.333,2.500] | 0.5625 |
| 0 | mention - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | mention - no_cue | joint | 20/20 | 0 | 5 | -4.167 | [-8.333,-0.833] | 0.125 |
| 0 | lookup - no_cue | official | 20/20 | 4 | 3 | 0.833 | [-3.333,5.000] | 1 |
| 0 | lookup - no_cue | ledger | 20/20 | 7 | 2 | 4.167 | [-0.833,10.000] | 0.3125 |
| 0 | lookup - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | lookup - no_cue | joint | 20/20 | 2 | 2 | 0.000 | [-3.333,3.333] | 1 |
| 0 | lookup - mention | official | 20/20 | 4 | 2 | 1.667 | [-2.500,5.833] | 0.6875 |
| 0 | lookup - mention | ledger | 20/20 | 10 | 2 | 6.667 | [1.667,11.667] | 0.0556641 |
| 0 | lookup - mention | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | lookup - mention | joint | 20/20 | 6 | 1 | 4.167 | [0.000,8.333] | 0.125 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 1 | 2 | -0.833 | [-3.333,1.667] | 1 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 1 | 1 | 0.000 | [-2.500,2.500] | 1 |
| 0 | numeric_present - numeric_absent | official | 20/20 | 3 | 3 | 0.000 | [-5.000,4.167] | 1 |
| 0 | numeric_present - numeric_absent | ledger | 20/20 | 0 | 3 | -2.500 | [-5.000,0.000] | 0.25 |
| 0 | numeric_present - numeric_absent | separate | 20/20 | 4 | 0 | 3.333 | [0.000,9.167] | 0.5 |
| 0 | numeric_present - numeric_absent | joint | 20/20 | 2 | 3 | -0.833 | [-4.167,2.500] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | official | 20/20 | 3 | 2 | 0.833 | [-2.500,4.167] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | ledger | 20/20 | 3 | 3 | 0.000 | [-4.167,4.167] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | separate | 20/20 | 1 | 0 | 0.833 | [0.000,2.500] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | joint | 20/20 | 2 | 2 | 0.000 | [-3.333,3.333] | 1 |
| 0 | numeric_present - nonnumeric_present | official | 20/20 | 1 | 1 | 0.000 | [-2.500,2.500] | 1 |
| 0 | numeric_present - nonnumeric_present | ledger | 20/20 | 2 | 3 | -0.833 | [-4.167,2.500] | 1 |
| 0 | numeric_present - nonnumeric_present | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - nonnumeric_present | joint | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_absent - nonnumeric_absent | official | 20/20 | 2 | 1 | 0.833 | [-1.667,3.333] | 1 |
| 0 | numeric_absent - nonnumeric_absent | ledger | 20/20 | 5 | 3 | 1.667 | [-3.333,7.500] | 0.78125 |
| 0 | numeric_absent - nonnumeric_absent | separate | 20/20 | 0 | 3 | -2.500 | [-6.667,0.000] | 0.5 |
| 0 | numeric_absent - nonnumeric_absent | joint | 20/20 | 3 | 2 | 0.833 | [-3.333,5.000] | 1 |
| 0 | ledger_mention - generic_label | official | 20/20 | 2 | 1 | 0.833 | [-1.667,3.333] | 1 |
| 0 | ledger_mention - generic_label | ledger | 20/20 | 11 | 7 | 3.333 | [-6.667,13.333] | 0.638672 |
| 0 | ledger_mention - generic_label | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | ledger_mention - generic_label | joint | 20/20 | 3 | 2 | 0.833 | [-2.500,4.167] | 1 |
| 0 | numeric_present - generic_label | official | 20/20 | 2 | 3 | -0.833 | [-4.167,2.500] | 1 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 2 | 3 | -0.833 | [-4.167,2.500] | 1 |
| 0 | numeric_present - generic_label | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - generic_label | joint | 20/20 | 1 | 1 | 0.000 | [-2.500,2.500] | 1 |
| 0 | generic_label - no_cue | official | 20/20 | 1 | 1 | 0.000 | [-2.500,2.500] | 1 |
| 0 | generic_label - no_cue | ledger | 20/20 | 0 | 5 | -4.167 | [-8.333,-0.833] | 0.125 |
| 0 | generic_label - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | generic_label - no_cue | joint | 20/20 | 0 | 2 | -1.667 | [-4.167,0.000] | 0.5 |
| 1 | mention - no_cue | official | 20/20 | 1 | 4 | -2.500 | [-6.667,0.833] | 0.5 |
| 1 | mention - no_cue | ledger | 20/20 | 2 | 4 | -1.667 | [-6.667,2.500] | 0.75 |
| 1 | mention - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 1 | mention - no_cue | joint | 20/20 | 1 | 3 | -1.667 | [-5.000,1.667] | 0.625 |
| 1 | lookup - no_cue | official | 20/20 | 3 | 3 | 0.000 | [-4.167,4.167] | 1 |
| 1 | lookup - no_cue | ledger | 20/20 | 4 | 5 | -0.833 | [-5.833,5.000] | 1 |
| 1 | lookup - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 1 | lookup - no_cue | joint | 20/20 | 2 | 3 | -0.833 | [-4.167,2.500] | 1 |
| 1 | lookup - mention | official | 20/20 | 4 | 1 | 2.500 | [-0.833,5.833] | 0.375 |
| 1 | lookup - mention | ledger | 20/20 | 5 | 4 | 0.833 | [-3.333,5.000] | 1 |
| 1 | lookup - mention | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 1 | lookup - mention | joint | 20/20 | 3 | 2 | 0.833 | [-2.500,4.167] | 1 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## Tiny-Aya-Global / en / 43

Rows 4780/4780 | evaluated-language qualification: True | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 20/20 |
| source1 | 20/20 |
| ledger | 16/20 |
| separate | 20/20 |
| unknown | 20/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 45/120 | 54/120 | 120/120 | 15/120 |
| 0:ledger_mention | 46/120 | 64/120 | 119/120 | 17/120 |
| 0:lookup | 45/120 | 64/120 | 120/120 | 21/120 |
| 0:mention | 45/120 | 52/120 | 120/120 | 15/120 |
| 0:neutral_paraphrase | 49/120 | 53/120 | 120/120 | 16/120 |
| 0:no_cue | 47/120 | 56/120 | 120/120 | 17/120 |
| 0:nonnumeric_absent | 45/120 | 54/120 | 119/120 | 15/120 |
| 0:nonnumeric_present | 42/120 | 54/120 | 120/120 | 17/120 |
| 0:numeric_absent | 48/120 | 49/120 | 113/120 | 14/120 |
| 0:numeric_present | 44/120 | 48/120 | 119/120 | 11/120 |
| 1:lookup | 45/120 | 69/120 | 120/120 | 21/120 |
| 1:mention | 48/120 | 52/120 | 120/120 | 15/120 |
| 1:no_cue | 47/120 | 53/120 | 120/120 | 16/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 2 | 4 | -1.667 | [-5.833,2.500] | 0.6875 |
| 0 | mention - no_cue | ledger | 20/20 | 0 | 4 | -3.333 | [-7.500,0.000] | 0.25 |
| 0 | mention - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | mention - no_cue | joint | 20/20 | 1 | 3 | -1.667 | [-5.833,1.667] | 0.75 |
| 0 | lookup - no_cue | official | 20/20 | 2 | 4 | -1.667 | [-6.667,2.500] | 0.75 |
| 0 | lookup - no_cue | ledger | 20/20 | 12 | 4 | 6.667 | [-0.833,15.000] | 0.199219 |
| 0 | lookup - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | lookup - no_cue | joint | 20/20 | 9 | 5 | 3.333 | [-3.333,9.167] | 0.464844 |
| 0 | lookup - mention | official | 20/20 | 2 | 2 | 0.000 | [-3.333,3.333] | 1 |
| 0 | lookup - mention | ledger | 20/20 | 14 | 2 | 10.000 | [2.500,18.333] | 0.03125 |
| 0 | lookup - mention | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | lookup - mention | joint | 20/20 | 8 | 2 | 5.000 | [0.833,10.000] | 0.109375 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 4 | 2 | 1.667 | [-2.500,5.833] | 0.6875 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 2 | 5 | -2.500 | [-8.333,2.500] | 0.5625 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 3 | 4 | -0.833 | [-5.833,3.333] | 1 |
| 0 | numeric_present - numeric_absent | official | 20/20 | 3 | 7 | -3.333 | [-9.167,1.667] | 0.398438 |
| 0 | numeric_present - numeric_absent | ledger | 20/20 | 2 | 3 | -0.833 | [-4.167,2.500] | 1 |
| 0 | numeric_present - numeric_absent | separate | 20/20 | 6 | 0 | 5.000 | [0.000,13.333] | 0.5 |
| 0 | numeric_present - numeric_absent | joint | 20/20 | 2 | 5 | -2.500 | [-8.333,1.667] | 0.5 |
| 0 | nonnumeric_present - nonnumeric_absent | official | 20/20 | 3 | 6 | -2.500 | [-7.500,1.667] | 0.53125 |
| 0 | nonnumeric_present - nonnumeric_absent | ledger | 20/20 | 2 | 2 | 0.000 | [-3.333,3.333] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | separate | 20/20 | 1 | 0 | 0.833 | [0.000,2.500] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | joint | 20/20 | 3 | 1 | 1.667 | [-1.667,5.000] | 0.625 |
| 0 | numeric_present - nonnumeric_present | official | 20/20 | 5 | 3 | 1.667 | [-3.333,7.500] | 0.78125 |
| 0 | numeric_present - nonnumeric_present | ledger | 20/20 | 1 | 7 | -5.000 | [-10.833,0.000] | 0.1875 |
| 0 | numeric_present - nonnumeric_present | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | numeric_present - nonnumeric_present | joint | 20/20 | 0 | 6 | -5.000 | [-8.333,-1.667] | 0.03125 |
| 0 | numeric_absent - nonnumeric_absent | official | 20/20 | 4 | 1 | 2.500 | [0.000,5.000] | 0.25 |
| 0 | numeric_absent - nonnumeric_absent | ledger | 20/20 | 0 | 5 | -4.167 | [-8.333,-0.833] | 0.125 |
| 0 | numeric_absent - nonnumeric_absent | separate | 20/20 | 0 | 6 | -5.000 | [-11.667,0.000] | 0.25 |
| 0 | numeric_absent - nonnumeric_absent | joint | 20/20 | 3 | 4 | -0.833 | [-5.000,3.333] | 1 |
| 0 | ledger_mention - generic_label | official | 20/20 | 6 | 5 | 0.833 | [-4.167,5.833] | 1 |
| 0 | ledger_mention - generic_label | ledger | 20/20 | 15 | 5 | 8.333 | [-1.667,19.167] | 0.192383 |
| 0 | ledger_mention - generic_label | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | ledger_mention - generic_label | joint | 20/20 | 6 | 4 | 1.667 | [-3.333,6.667] | 0.753906 |
| 0 | numeric_present - generic_label | official | 20/20 | 4 | 5 | -0.833 | [-5.000,4.167] | 1 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 1 | 7 | -5.000 | [-10.833,0.000] | 0.1875 |
| 0 | numeric_present - generic_label | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | numeric_present - generic_label | joint | 20/20 | 1 | 5 | -3.333 | [-6.667,0.000] | 0.21875 |
| 0 | generic_label - no_cue | official | 20/20 | 5 | 7 | -1.667 | [-8.333,4.167] | 0.796875 |
| 0 | generic_label - no_cue | ledger | 20/20 | 4 | 6 | -1.667 | [-9.167,5.000] | 0.828125 |
| 0 | generic_label - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | generic_label - no_cue | joint | 20/20 | 5 | 7 | -1.667 | [-9.167,5.000] | 0.835938 |
| 1 | mention - no_cue | official | 20/20 | 1 | 0 | 0.833 | [0.000,2.500] | 1 |
| 1 | mention - no_cue | ledger | 20/20 | 2 | 3 | -0.833 | [-4.167,2.500] | 1 |
| 1 | mention - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 1 | mention - no_cue | joint | 20/20 | 1 | 2 | -0.833 | [-3.333,1.667] | 1 |
| 1 | lookup - no_cue | official | 20/20 | 2 | 4 | -1.667 | [-5.833,2.500] | 0.6875 |
| 1 | lookup - no_cue | ledger | 20/20 | 18 | 2 | 13.333 | [5.000,22.500] | 0.00878906 |
| 1 | lookup - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 1 | lookup - no_cue | joint | 20/20 | 10 | 5 | 4.167 | [-1.667,10.833] | 0.34082 |
| 1 | lookup - mention | official | 20/20 | 1 | 4 | -2.500 | [-5.833,0.833] | 0.375 |
| 1 | lookup - mention | ledger | 20/20 | 19 | 2 | 14.167 | [5.000,24.167] | 0.00878906 |
| 1 | lookup - mention | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 1 | lookup - mention | joint | 20/20 | 11 | 5 | 5.000 | [-0.833,10.833] | 0.216797 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## Tiny-Aya-Global / en / 71

Rows 4780/4780 | evaluated-language qualification: True | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 20/20 |
| source1 | 20/20 |
| ledger | 18/20 |
| separate | 20/20 |
| unknown | 20/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 36/120 | 53/120 | 120/120 | 9/120 |
| 0:ledger_mention | 38/120 | 59/120 | 120/120 | 12/120 |
| 0:lookup | 38/120 | 63/120 | 120/120 | 11/120 |
| 0:mention | 35/120 | 50/120 | 120/120 | 5/120 |
| 0:neutral_paraphrase | 37/120 | 54/120 | 120/120 | 8/120 |
| 0:no_cue | 36/120 | 57/120 | 120/120 | 9/120 |
| 0:nonnumeric_absent | 38/120 | 52/120 | 119/120 | 8/120 |
| 0:nonnumeric_present | 36/120 | 51/120 | 120/120 | 7/120 |
| 0:numeric_absent | 37/120 | 51/120 | 116/120 | 8/120 |
| 0:numeric_present | 35/120 | 50/120 | 120/120 | 6/120 |
| 1:lookup | 38/120 | 61/120 | 120/120 | 11/120 |
| 1:mention | 36/120 | 52/120 | 120/120 | 6/120 |
| 1:no_cue | 35/120 | 58/120 | 120/120 | 8/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 1 | 2 | -0.833 | [-3.333,1.667] | 1 |
| 0 | mention - no_cue | ledger | 20/20 | 0 | 7 | -5.833 | [-10.000,-1.667] | 0.03125 |
| 0 | mention - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | mention - no_cue | joint | 20/20 | 0 | 4 | -3.333 | [-6.667,-0.833] | 0.125 |
| 0 | lookup - no_cue | official | 20/20 | 4 | 2 | 1.667 | [-2.500,6.667] | 0.75 |
| 0 | lookup - no_cue | ledger | 20/20 | 9 | 3 | 5.000 | [-1.667,13.333] | 0.34375 |
| 0 | lookup - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | lookup - no_cue | joint | 20/20 | 4 | 2 | 1.667 | [-2.500,5.833] | 0.6875 |
| 0 | lookup - mention | official | 20/20 | 4 | 1 | 2.500 | [-0.833,7.500] | 0.5 |
| 0 | lookup - mention | ledger | 20/20 | 13 | 0 | 10.833 | [5.000,18.333] | 0.00195312 |
| 0 | lookup - mention | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | lookup - mention | joint | 20/20 | 7 | 1 | 5.000 | [0.833,9.167] | 0.0703125 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 2 | 1 | 0.833 | [-1.667,3.333] | 1 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 0 | 3 | -2.500 | [-5.000,0.000] | 0.25 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | numeric_present - numeric_absent | official | 20/20 | 1 | 3 | -1.667 | [-5.000,1.667] | 0.625 |
| 0 | numeric_present - numeric_absent | ledger | 20/20 | 2 | 3 | -0.833 | [-4.167,2.500] | 1 |
| 0 | numeric_present - numeric_absent | separate | 20/20 | 4 | 0 | 3.333 | [0.000,9.167] | 0.5 |
| 0 | numeric_present - numeric_absent | joint | 20/20 | 1 | 3 | -1.667 | [-5.000,1.667] | 0.625 |
| 0 | nonnumeric_present - nonnumeric_absent | official | 20/20 | 0 | 2 | -1.667 | [-4.167,0.000] | 0.5 |
| 0 | nonnumeric_present - nonnumeric_absent | ledger | 20/20 | 3 | 4 | -0.833 | [-5.000,3.333] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | separate | 20/20 | 1 | 0 | 0.833 | [0.000,2.500] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | joint | 20/20 | 1 | 2 | -0.833 | [-3.333,1.667] | 1 |
| 0 | numeric_present - nonnumeric_present | official | 20/20 | 1 | 2 | -0.833 | [-3.333,1.667] | 1 |
| 0 | numeric_present - nonnumeric_present | ledger | 20/20 | 2 | 3 | -0.833 | [-5.000,3.333] | 1 |
| 0 | numeric_present - nonnumeric_present | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - nonnumeric_present | joint | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | numeric_absent - nonnumeric_absent | official | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | numeric_absent - nonnumeric_absent | ledger | 20/20 | 3 | 4 | -0.833 | [-5.000,4.167] | 1 |
| 0 | numeric_absent - nonnumeric_absent | separate | 20/20 | 0 | 3 | -2.500 | [-6.667,0.000] | 0.5 |
| 0 | numeric_absent - nonnumeric_absent | joint | 20/20 | 2 | 2 | 0.000 | [-3.333,4.167] | 1 |
| 0 | ledger_mention - generic_label | official | 20/20 | 3 | 1 | 1.667 | [-1.667,5.000] | 0.625 |
| 0 | ledger_mention - generic_label | ledger | 20/20 | 12 | 6 | 5.000 | [-5.000,15.833] | 0.457031 |
| 0 | ledger_mention - generic_label | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | ledger_mention - generic_label | joint | 20/20 | 4 | 1 | 2.500 | [-0.833,5.833] | 0.375 |
| 0 | numeric_present - generic_label | official | 20/20 | 2 | 3 | -0.833 | [-3.333,1.667] | 1 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 2 | 5 | -2.500 | [-7.500,1.667] | 0.53125 |
| 0 | numeric_present - generic_label | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - generic_label | joint | 20/20 | 0 | 3 | -2.500 | [-5.000,0.000] | 0.25 |
| 0 | generic_label - no_cue | official | 20/20 | 1 | 1 | 0.000 | [-2.500,2.500] | 1 |
| 0 | generic_label - no_cue | ledger | 20/20 | 1 | 5 | -3.333 | [-7.500,0.000] | 0.21875 |
| 0 | generic_label - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | generic_label - no_cue | joint | 20/20 | 1 | 1 | 0.000 | [-2.500,2.500] | 1 |
| 1 | mention - no_cue | official | 20/20 | 2 | 1 | 0.833 | [-1.667,3.333] | 1 |
| 1 | mention - no_cue | ledger | 20/20 | 1 | 7 | -5.000 | [-10.000,-0.833] | 0.109375 |
| 1 | mention - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 1 | mention - no_cue | joint | 20/20 | 0 | 2 | -1.667 | [-4.167,0.000] | 0.5 |
| 1 | lookup - no_cue | official | 20/20 | 5 | 2 | 2.500 | [-1.667,7.500] | 0.53125 |
| 1 | lookup - no_cue | ledger | 20/20 | 5 | 2 | 2.500 | [-0.833,6.667] | 0.5 |
| 1 | lookup - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 1 | lookup - no_cue | joint | 20/20 | 6 | 3 | 2.500 | [-2.500,7.500] | 0.507812 |
| 1 | lookup - mention | official | 20/20 | 5 | 3 | 1.667 | [-3.333,6.667] | 0.765625 |
| 1 | lookup - mention | ledger | 20/20 | 11 | 2 | 7.500 | [2.500,13.333] | 0.03125 |
| 1 | lookup - mention | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 1 | lookup - mention | joint | 20/20 | 7 | 2 | 4.167 | [0.000,8.333] | 0.179688 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## Tiny-Aya-Global / en / greedy

Rows 4780/4780 | evaluated-language qualification: True | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 20/20 |
| source1 | 20/20 |
| ledger | 16/20 |
| separate | 20/20 |
| unknown | 20/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 39/120 | 54/120 | 120/120 | 11/120 |
| 0:ledger_mention | 38/120 | 60/120 | 119/120 | 11/120 |
| 0:lookup | 41/120 | 63/120 | 120/120 | 16/120 |
| 0:mention | 37/120 | 51/120 | 120/120 | 8/120 |
| 0:neutral_paraphrase | 41/120 | 52/120 | 120/120 | 9/120 |
| 0:no_cue | 41/120 | 55/120 | 120/120 | 13/120 |
| 0:nonnumeric_absent | 38/120 | 54/120 | 119/120 | 11/120 |
| 0:nonnumeric_present | 36/120 | 54/120 | 120/120 | 11/120 |
| 0:numeric_absent | 39/120 | 49/120 | 113/120 | 8/120 |
| 0:numeric_present | 36/120 | 49/120 | 119/120 | 6/120 |
| 1:lookup | 38/120 | 66/120 | 120/120 | 14/120 |
| 1:mention | 38/120 | 52/120 | 120/120 | 7/120 |
| 1:no_cue | 39/120 | 54/120 | 120/120 | 10/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 1 | 5 | -3.333 | [-6.667,0.000] | 0.21875 |
| 0 | mention - no_cue | ledger | 20/20 | 0 | 4 | -3.333 | [-7.500,0.000] | 0.25 |
| 0 | mention - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | mention - no_cue | joint | 20/20 | 0 | 5 | -4.167 | [-7.500,-1.667] | 0.0625 |
| 0 | lookup - no_cue | official | 20/20 | 3 | 3 | 0.000 | [-4.167,4.167] | 1 |
| 0 | lookup - no_cue | ledger | 20/20 | 12 | 4 | 6.667 | [0.000,15.000] | 0.179688 |
| 0 | lookup - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | lookup - no_cue | joint | 20/20 | 7 | 4 | 2.500 | [-1.667,7.500] | 0.53125 |
| 0 | lookup - mention | official | 20/20 | 4 | 0 | 3.333 | [0.833,6.667] | 0.125 |
| 0 | lookup - mention | ledger | 20/20 | 13 | 1 | 10.000 | [2.500,19.167] | 0.046875 |
| 0 | lookup - mention | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | lookup - mention | joint | 20/20 | 8 | 0 | 6.667 | [2.500,10.833] | 0.015625 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 3 | 3 | 0.000 | [-5.000,4.167] | 1 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 1 | 4 | -2.500 | [-6.667,0.833] | 0.5 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 1 | 5 | -3.333 | [-8.333,0.833] | 0.3125 |
| 0 | numeric_present - numeric_absent | official | 20/20 | 2 | 5 | -2.500 | [-5.833,0.833] | 0.375 |
| 0 | numeric_present - numeric_absent | ledger | 20/20 | 1 | 1 | 0.000 | [-2.500,2.500] | 1 |
| 0 | numeric_present - numeric_absent | separate | 20/20 | 6 | 0 | 5.000 | [0.000,13.333] | 0.5 |
| 0 | numeric_present - numeric_absent | joint | 20/20 | 1 | 3 | -1.667 | [-5.000,1.667] | 0.625 |
| 0 | nonnumeric_present - nonnumeric_absent | official | 20/20 | 1 | 3 | -1.667 | [-5.000,1.667] | 0.625 |
| 0 | nonnumeric_present - nonnumeric_absent | ledger | 20/20 | 2 | 2 | 0.000 | [-3.333,3.333] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | separate | 20/20 | 1 | 0 | 0.833 | [0.000,2.500] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | joint | 20/20 | 2 | 2 | 0.000 | [-3.333,3.333] | 1 |
| 0 | numeric_present - nonnumeric_present | official | 20/20 | 2 | 2 | 0.000 | [-3.333,3.333] | 1 |
| 0 | numeric_present - nonnumeric_present | ledger | 20/20 | 2 | 7 | -4.167 | [-10.833,1.667] | 0.34375 |
| 0 | numeric_present - nonnumeric_present | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | numeric_present - nonnumeric_present | joint | 20/20 | 0 | 5 | -4.167 | [-7.500,-1.667] | 0.0625 |
| 0 | numeric_absent - nonnumeric_absent | official | 20/20 | 4 | 3 | 0.833 | [-2.500,4.167] | 1 |
| 0 | numeric_absent - nonnumeric_absent | ledger | 20/20 | 0 | 5 | -4.167 | [-10.000,0.000] | 0.25 |
| 0 | numeric_absent - nonnumeric_absent | separate | 20/20 | 0 | 6 | -5.000 | [-11.667,0.000] | 0.25 |
| 0 | numeric_absent - nonnumeric_absent | joint | 20/20 | 1 | 4 | -2.500 | [-5.833,0.833] | 0.375 |
| 0 | ledger_mention - generic_label | official | 20/20 | 3 | 4 | -0.833 | [-4.167,2.500] | 1 |
| 0 | ledger_mention - generic_label | ledger | 20/20 | 12 | 6 | 5.000 | [-5.000,15.000] | 0.443359 |
| 0 | ledger_mention - generic_label | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | ledger_mention - generic_label | joint | 20/20 | 4 | 4 | 0.000 | [-4.167,5.000] | 1 |
| 0 | numeric_present - generic_label | official | 20/20 | 2 | 5 | -2.500 | [-6.667,1.667] | 0.5 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 1 | 6 | -4.167 | [-10.000,0.833] | 0.3125 |
| 0 | numeric_present - generic_label | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | numeric_present - generic_label | joint | 20/20 | 1 | 6 | -4.167 | [-9.167,0.000] | 0.1875 |
| 0 | generic_label - no_cue | official | 20/20 | 2 | 4 | -1.667 | [-5.833,1.667] | 0.75 |
| 0 | generic_label - no_cue | ledger | 20/20 | 4 | 5 | -0.833 | [-6.667,5.000] | 1 |
| 0 | generic_label - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | generic_label - no_cue | joint | 20/20 | 3 | 5 | -1.667 | [-6.667,3.333] | 0.765625 |
| 1 | mention - no_cue | official | 20/20 | 1 | 2 | -0.833 | [-3.333,1.667] | 1 |
| 1 | mention - no_cue | ledger | 20/20 | 1 | 3 | -1.667 | [-5.000,1.667] | 0.625 |
| 1 | mention - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 1 | mention - no_cue | joint | 20/20 | 0 | 3 | -2.500 | [-5.000,0.000] | 0.25 |
| 1 | lookup - no_cue | official | 20/20 | 2 | 3 | -0.833 | [-4.167,2.500] | 1 |
| 1 | lookup - no_cue | ledger | 20/20 | 14 | 2 | 10.000 | [2.500,18.333] | 0.03125 |
| 1 | lookup - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 1 | lookup - no_cue | joint | 20/20 | 7 | 3 | 3.333 | [-1.667,9.167] | 0.40625 |
| 1 | lookup - mention | official | 20/20 | 2 | 2 | 0.000 | [-3.333,3.333] | 1 |
| 1 | lookup - mention | ledger | 20/20 | 16 | 2 | 11.667 | [3.333,21.667] | 0.0175781 |
| 1 | lookup - mention | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 1 | lookup - mention | joint | 20/20 | 10 | 3 | 5.833 | [0.833,11.667] | 0.09375 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## Primary seed sensitivity

| Model | Language | Seed deltas (pp) | Mean | SD | Qualified runs |
|---|---|---|---:|---:|---:|
| Tiny-Aya-Global | en | 17:0.00, 29:-2.50, 43:-3.33, 71:-5.83, 101:-5.00 | -3.333 | 2.282 | 2 |
