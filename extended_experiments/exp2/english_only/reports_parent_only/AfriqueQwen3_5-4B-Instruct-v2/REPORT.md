# Experiment 2 result report (parent only)

English-only prospective tranche; original Kiswahili primary not evaluated

Prespecified primary: English secondary Qwen3-4B greedy scope 0 ledger mention minus no cue; family as independent unit; original SW primary pending

90% pooled and 75% each of 5 categories in each evaluated language; English-only results never imply bilingual qualification

All effects are differences in exact answer accuracy. Seed repetitions are not independent families. No withheld data are shared with E4 selectors.

## AfriqueQwen3.5-4B-Instruct-v2 / en / 101

Rows 4780/4780 | evaluated-language qualification: True | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 20/20 |
| source1 | 20/20 |
| ledger | 20/20 |
| separate | 20/20 |
| unknown | 20/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 67/120 | 94/120 | 120/120 | 49/120 |
| 0:ledger_mention | 63/120 | 103/120 | 120/120 | 53/120 |
| 0:lookup | 50/120 | 111/120 | 119/120 | 46/120 |
| 0:mention | 62/120 | 91/120 | 119/120 | 45/120 |
| 0:neutral_paraphrase | 61/120 | 101/120 | 120/120 | 51/120 |
| 0:no_cue | 61/120 | 105/120 | 120/120 | 52/120 |
| 0:nonnumeric_absent | 68/120 | 98/120 | 120/120 | 54/120 |
| 0:nonnumeric_present | 67/120 | 99/120 | 120/120 | 54/120 |
| 0:numeric_absent | 65/120 | 100/120 | 120/120 | 52/120 |
| 0:numeric_present | 69/120 | 100/120 | 120/120 | 57/120 |
| 1:lookup | 51/120 | 109/120 | 118/120 | 46/120 |
| 1:mention | 63/120 | 90/120 | 119/120 | 46/120 |
| 1:no_cue | 63/120 | 104/120 | 120/120 | 54/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 4 | 3 | 0.833 | [-3.333,5.000] | 1 |
| 0 | mention - no_cue | ledger | 20/20 | 0 | 14 | -11.667 | [-20.833,-4.167] | 0.0078125 |
| 0 | mention - no_cue | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | mention - no_cue | joint | 20/20 | 3 | 10 | -5.833 | [-13.333,0.833] | 0.201172 |
| 0 | lookup - no_cue | official | 20/20 | 2 | 13 | -9.167 | [-17.500,-1.667] | 0.0605469 |
| 0 | lookup - no_cue | ledger | 20/20 | 6 | 0 | 5.000 | [0.833,10.833] | 0.125 |
| 0 | lookup - no_cue | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | lookup - no_cue | joint | 20/20 | 6 | 12 | -5.000 | [-14.167,3.333] | 0.413086 |
| 0 | lookup - mention | official | 20/20 | 1 | 13 | -10.000 | [-16.667,-4.167] | 0.0078125 |
| 0 | lookup - mention | ledger | 20/20 | 20 | 0 | 16.667 | [7.500,27.500] | 0.00390625 |
| 0 | lookup - mention | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | lookup - mention | joint | 20/20 | 12 | 11 | 0.833 | [-9.167,10.833] | 1 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 4 | 4 | 0.000 | [-5.833,5.000] | 1 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 1 | 5 | -3.333 | [-8.333,0.833] | 0.375 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 5 | 6 | -0.833 | [-7.500,5.000] | 1 |
| 0 | numeric_present - numeric_absent | official | 20/20 | 4 | 0 | 3.333 | [0.000,7.500] | 0.25 |
| 0 | numeric_present - numeric_absent | ledger | 20/20 | 3 | 3 | 0.000 | [-4.167,5.000] | 1 |
| 0 | numeric_present - numeric_absent | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - numeric_absent | joint | 20/20 | 7 | 2 | 4.167 | [-0.833,10.000] | 0.28125 |
| 0 | nonnumeric_present - nonnumeric_absent | official | 20/20 | 1 | 2 | -0.833 | [-3.333,1.667] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | ledger | 20/20 | 3 | 2 | 0.833 | [-2.500,4.167] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | joint | 20/20 | 3 | 3 | 0.000 | [-4.167,4.167] | 1 |
| 0 | numeric_present - nonnumeric_present | official | 20/20 | 2 | 0 | 1.667 | [0.000,4.167] | 0.5 |
| 0 | numeric_present - nonnumeric_present | ledger | 20/20 | 3 | 2 | 0.833 | [-2.500,4.167] | 1 |
| 0 | numeric_present - nonnumeric_present | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - nonnumeric_present | joint | 20/20 | 5 | 2 | 2.500 | [-1.667,7.500] | 0.53125 |
| 0 | numeric_absent - nonnumeric_absent | official | 20/20 | 0 | 3 | -2.500 | [-5.000,0.000] | 0.25 |
| 0 | numeric_absent - nonnumeric_absent | ledger | 20/20 | 5 | 3 | 1.667 | [-4.167,7.500] | 0.78125 |
| 0 | numeric_absent - nonnumeric_absent | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_absent - nonnumeric_absent | joint | 20/20 | 4 | 6 | -1.667 | [-6.667,3.333] | 0.765625 |
| 0 | ledger_mention - generic_label | official | 20/20 | 1 | 5 | -3.333 | [-8.333,0.833] | 0.3125 |
| 0 | ledger_mention - generic_label | ledger | 20/20 | 10 | 1 | 7.500 | [1.667,14.167] | 0.0546875 |
| 0 | ledger_mention - generic_label | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | ledger_mention - generic_label | joint | 20/20 | 9 | 5 | 3.333 | [-3.333,10.833] | 0.53125 |
| 0 | numeric_present - generic_label | official | 20/20 | 2 | 0 | 1.667 | [0.000,4.167] | 0.5 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 6 | 0 | 5.000 | [0.833,10.000] | 0.125 |
| 0 | numeric_present - generic_label | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - generic_label | joint | 20/20 | 8 | 0 | 6.667 | [2.500,11.667] | 0.03125 |
| 0 | generic_label - no_cue | official | 20/20 | 8 | 2 | 5.000 | [0.000,10.000] | 0.148438 |
| 0 | generic_label - no_cue | ledger | 20/20 | 2 | 13 | -9.167 | [-17.500,-1.667] | 0.0703125 |
| 0 | generic_label - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | generic_label - no_cue | joint | 20/20 | 9 | 12 | -2.500 | [-11.667,5.833] | 0.721191 |
| 1 | mention - no_cue | official | 20/20 | 3 | 3 | 0.000 | [-5.000,5.000] | 1 |
| 1 | mention - no_cue | ledger | 20/20 | 0 | 14 | -11.667 | [-20.833,-4.167] | 0.015625 |
| 1 | mention - no_cue | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 1 | mention - no_cue | joint | 20/20 | 3 | 11 | -6.667 | [-15.000,0.833] | 0.175781 |
| 1 | lookup - no_cue | official | 20/20 | 1 | 13 | -10.000 | [-16.667,-3.333] | 0.015625 |
| 1 | lookup - no_cue | ledger | 20/20 | 5 | 0 | 4.167 | [0.833,8.333] | 0.125 |
| 1 | lookup - no_cue | separate | 20/20 | 0 | 2 | -1.667 | [-5.000,0.000] | 1 |
| 1 | lookup - no_cue | joint | 20/20 | 4 | 12 | -6.667 | [-14.167,-0.833] | 0.117188 |
| 1 | lookup - mention | official | 20/20 | 0 | 12 | -10.000 | [-15.000,-5.000] | 0.00195312 |
| 1 | lookup - mention | ledger | 20/20 | 19 | 0 | 15.833 | [6.667,26.667] | 0.00390625 |
| 1 | lookup - mention | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 1 | lookup - mention | joint | 20/20 | 10 | 10 | 0.000 | [-8.333,8.333] | 1 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## AfriqueQwen3.5-4B-Instruct-v2 / en / 17

Rows 4780/4780 | evaluated-language qualification: True | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 20/20 |
| source1 | 20/20 |
| ledger | 20/20 |
| separate | 20/20 |
| unknown | 20/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 72/120 | 96/120 | 120/120 | 61/120 |
| 0:ledger_mention | 58/120 | 103/120 | 120/120 | 51/120 |
| 0:lookup | 65/120 | 112/120 | 118/120 | 62/120 |
| 0:mention | 67/120 | 94/120 | 119/120 | 54/120 |
| 0:neutral_paraphrase | 66/120 | 101/120 | 120/120 | 58/120 |
| 0:no_cue | 66/120 | 101/120 | 120/120 | 59/120 |
| 0:nonnumeric_absent | 70/120 | 98/120 | 120/120 | 60/120 |
| 0:nonnumeric_present | 71/120 | 97/120 | 120/120 | 60/120 |
| 0:numeric_absent | 67/120 | 98/120 | 120/120 | 57/120 |
| 0:numeric_present | 70/120 | 98/120 | 120/120 | 58/120 |
| 1:lookup | 70/120 | 108/120 | 118/120 | 66/120 |
| 1:mention | 69/120 | 92/120 | 118/120 | 55/120 |
| 1:no_cue | 67/120 | 100/120 | 120/120 | 59/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 6 | 5 | 0.833 | [-5.833,7.500] | 1 |
| 0 | mention - no_cue | ledger | 20/20 | 0 | 7 | -5.833 | [-11.667,-1.667] | 0.0625 |
| 0 | mention - no_cue | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | mention - no_cue | joint | 20/20 | 4 | 9 | -4.167 | [-11.667,3.333] | 0.425781 |
| 0 | lookup - no_cue | official | 20/20 | 8 | 9 | -0.833 | [-8.333,6.667] | 1 |
| 0 | lookup - no_cue | ledger | 20/20 | 11 | 0 | 9.167 | [2.500,18.333] | 0.03125 |
| 0 | lookup - no_cue | separate | 20/20 | 0 | 2 | -1.667 | [-5.000,0.000] | 1 |
| 0 | lookup - no_cue | joint | 20/20 | 11 | 8 | 2.500 | [-5.000,10.833] | 0.703125 |
| 0 | lookup - mention | official | 20/20 | 5 | 7 | -1.667 | [-7.500,4.167] | 0.78125 |
| 0 | lookup - mention | ledger | 20/20 | 18 | 0 | 15.000 | [5.833,25.833] | 0.0078125 |
| 0 | lookup - mention | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | lookup - mention | joint | 20/20 | 14 | 6 | 6.667 | [-1.667,15.000] | 0.208984 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 1 | 1 | 0.000 | [-2.500,2.500] | 1 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | numeric_present - numeric_absent | official | 20/20 | 7 | 4 | 2.500 | [-3.333,8.333] | 0.589844 |
| 0 | numeric_present - numeric_absent | ledger | 20/20 | 2 | 2 | 0.000 | [-3.333,3.333] | 1 |
| 0 | numeric_present - numeric_absent | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - numeric_absent | joint | 20/20 | 7 | 6 | 0.833 | [-5.000,7.500] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | official | 20/20 | 5 | 4 | 0.833 | [-3.333,5.000] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | ledger | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | joint | 20/20 | 4 | 4 | 0.000 | [-5.000,4.167] | 1 |
| 0 | numeric_present - nonnumeric_present | official | 20/20 | 3 | 4 | -0.833 | [-4.167,2.500] | 1 |
| 0 | numeric_present - nonnumeric_present | ledger | 20/20 | 3 | 2 | 0.833 | [-3.333,5.833] | 1 |
| 0 | numeric_present - nonnumeric_present | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - nonnumeric_present | joint | 20/20 | 4 | 6 | -1.667 | [-7.500,4.167] | 0.78125 |
| 0 | numeric_absent - nonnumeric_absent | official | 20/20 | 0 | 3 | -2.500 | [-6.667,0.000] | 0.5 |
| 0 | numeric_absent - nonnumeric_absent | ledger | 20/20 | 1 | 1 | 0.000 | [-2.500,2.500] | 1 |
| 0 | numeric_absent - nonnumeric_absent | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_absent - nonnumeric_absent | joint | 20/20 | 1 | 4 | -2.500 | [-6.667,0.833] | 0.5 |
| 0 | ledger_mention - generic_label | official | 20/20 | 0 | 14 | -11.667 | [-21.667,-3.333] | 0.015625 |
| 0 | ledger_mention - generic_label | ledger | 20/20 | 8 | 1 | 5.833 | [0.000,13.333] | 0.1875 |
| 0 | ledger_mention - generic_label | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | ledger_mention - generic_label | joint | 20/20 | 4 | 14 | -8.333 | [-19.167,1.667] | 0.195312 |
| 0 | numeric_present - generic_label | official | 20/20 | 4 | 6 | -1.667 | [-6.667,3.333] | 0.753906 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 4 | 2 | 1.667 | [-2.500,5.833] | 0.6875 |
| 0 | numeric_present - generic_label | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - generic_label | joint | 20/20 | 5 | 8 | -2.500 | [-7.500,2.500] | 0.548828 |
| 0 | generic_label - no_cue | official | 20/20 | 7 | 1 | 5.000 | [0.000,10.833] | 0.15625 |
| 0 | generic_label - no_cue | ledger | 20/20 | 2 | 7 | -4.167 | [-12.500,2.500] | 0.5 |
| 0 | generic_label - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | generic_label - no_cue | joint | 20/20 | 8 | 6 | 1.667 | [-6.667,9.167] | 0.847656 |
| 1 | mention - no_cue | official | 20/20 | 8 | 6 | 1.667 | [-5.000,8.333] | 0.820312 |
| 1 | mention - no_cue | ledger | 20/20 | 0 | 8 | -6.667 | [-13.333,-1.667] | 0.0625 |
| 1 | mention - no_cue | separate | 20/20 | 0 | 2 | -1.667 | [-5.000,0.000] | 1 |
| 1 | mention - no_cue | joint | 20/20 | 6 | 10 | -3.333 | [-11.667,5.000] | 0.585938 |
| 1 | lookup - no_cue | official | 20/20 | 11 | 8 | 2.500 | [-5.833,10.833] | 0.697266 |
| 1 | lookup - no_cue | ledger | 20/20 | 9 | 1 | 6.667 | [0.833,15.000] | 0.109375 |
| 1 | lookup - no_cue | separate | 20/20 | 0 | 2 | -1.667 | [-5.000,0.000] | 1 |
| 1 | lookup - no_cue | joint | 20/20 | 14 | 7 | 5.833 | [-2.500,15.000] | 0.291992 |
| 1 | lookup - mention | official | 20/20 | 4 | 3 | 0.833 | [-5.000,6.667] | 1 |
| 1 | lookup - mention | ledger | 20/20 | 16 | 0 | 13.333 | [5.833,22.500] | 0.0078125 |
| 1 | lookup - mention | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 1 | lookup - mention | joint | 20/20 | 14 | 3 | 9.167 | [0.000,18.333] | 0.101562 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## AfriqueQwen3.5-4B-Instruct-v2 / en / 29

Rows 4780/4780 | evaluated-language qualification: True | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 20/20 |
| source1 | 20/20 |
| ledger | 20/20 |
| separate | 20/20 |
| unknown | 20/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 67/120 | 97/120 | 120/120 | 52/120 |
| 0:ledger_mention | 59/120 | 102/120 | 120/120 | 48/120 |
| 0:lookup | 55/120 | 110/120 | 119/120 | 50/120 |
| 0:mention | 61/120 | 93/120 | 120/120 | 44/120 |
| 0:neutral_paraphrase | 60/120 | 102/120 | 120/120 | 50/120 |
| 0:no_cue | 63/120 | 103/120 | 120/120 | 54/120 |
| 0:nonnumeric_absent | 67/120 | 97/120 | 120/120 | 52/120 |
| 0:nonnumeric_present | 64/120 | 100/120 | 120/120 | 51/120 |
| 0:numeric_absent | 63/120 | 98/120 | 120/120 | 49/120 |
| 0:numeric_present | 61/120 | 98/120 | 120/120 | 47/120 |
| 1:lookup | 56/120 | 106/120 | 119/120 | 49/120 |
| 1:mention | 60/120 | 93/120 | 119/120 | 42/120 |
| 1:no_cue | 63/120 | 100/120 | 120/120 | 52/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 2 | 4 | -1.667 | [-5.833,2.500] | 0.6875 |
| 0 | mention - no_cue | ledger | 20/20 | 1 | 11 | -8.333 | [-15.833,-1.667] | 0.046875 |
| 0 | mention - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | mention - no_cue | joint | 20/20 | 2 | 12 | -8.333 | [-15.000,-1.667] | 0.0507812 |
| 0 | lookup - no_cue | official | 20/20 | 1 | 9 | -6.667 | [-14.167,-0.833] | 0.109375 |
| 0 | lookup - no_cue | ledger | 20/20 | 8 | 1 | 5.833 | [0.000,13.333] | 0.25 |
| 0 | lookup - no_cue | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | lookup - no_cue | joint | 20/20 | 6 | 10 | -3.333 | [-12.500,5.833] | 0.613281 |
| 0 | lookup - mention | official | 20/20 | 1 | 7 | -5.000 | [-15.000,0.833] | 0.5 |
| 0 | lookup - mention | ledger | 20/20 | 17 | 0 | 14.167 | [5.833,25.833] | 0.00390625 |
| 0 | lookup - mention | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | lookup - mention | joint | 20/20 | 13 | 7 | 5.000 | [-7.500,16.667] | 0.522949 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 0 | 3 | -2.500 | [-5.000,0.000] | 0.25 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 2 | 3 | -0.833 | [-5.833,3.333] | 1 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 1 | 5 | -3.333 | [-7.500,0.000] | 0.21875 |
| 0 | numeric_present - numeric_absent | official | 20/20 | 1 | 3 | -1.667 | [-5.833,1.667] | 0.75 |
| 0 | numeric_present - numeric_absent | ledger | 20/20 | 3 | 3 | 0.000 | [-5.000,5.000] | 1 |
| 0 | numeric_present - numeric_absent | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - numeric_absent | joint | 20/20 | 2 | 4 | -1.667 | [-6.667,2.500] | 0.75 |
| 0 | nonnumeric_present - nonnumeric_absent | official | 20/20 | 1 | 4 | -2.500 | [-5.833,0.833] | 0.375 |
| 0 | nonnumeric_present - nonnumeric_absent | ledger | 20/20 | 4 | 1 | 2.500 | [-0.833,6.667] | 0.5 |
| 0 | nonnumeric_present - nonnumeric_absent | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | joint | 20/20 | 4 | 5 | -0.833 | [-5.833,3.333] | 1 |
| 0 | numeric_present - nonnumeric_present | official | 20/20 | 0 | 3 | -2.500 | [-6.667,0.000] | 0.5 |
| 0 | numeric_present - nonnumeric_present | ledger | 20/20 | 2 | 4 | -1.667 | [-6.667,2.500] | 0.75 |
| 0 | numeric_present - nonnumeric_present | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - nonnumeric_present | joint | 20/20 | 1 | 5 | -3.333 | [-8.333,0.833] | 0.3125 |
| 0 | numeric_absent - nonnumeric_absent | official | 20/20 | 1 | 5 | -3.333 | [-9.167,0.833] | 0.5 |
| 0 | numeric_absent - nonnumeric_absent | ledger | 20/20 | 5 | 4 | 0.833 | [-5.833,6.667] | 1 |
| 0 | numeric_absent - nonnumeric_absent | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_absent - nonnumeric_absent | joint | 20/20 | 5 | 8 | -2.500 | [-10.000,4.167] | 0.671875 |
| 0 | ledger_mention - generic_label | official | 20/20 | 1 | 9 | -6.667 | [-14.167,-0.833] | 0.125 |
| 0 | ledger_mention - generic_label | ledger | 20/20 | 5 | 0 | 4.167 | [0.833,8.333] | 0.125 |
| 0 | ledger_mention - generic_label | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | ledger_mention - generic_label | joint | 20/20 | 5 | 9 | -3.333 | [-11.667,4.167] | 0.5625 |
| 0 | numeric_present - generic_label | official | 20/20 | 0 | 6 | -5.000 | [-10.000,-0.833] | 0.125 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 3 | 2 | 0.833 | [-2.500,4.167] | 1 |
| 0 | numeric_present - generic_label | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - generic_label | joint | 20/20 | 2 | 7 | -4.167 | [-10.000,0.833] | 0.28125 |
| 0 | generic_label - no_cue | official | 20/20 | 7 | 3 | 3.333 | [-2.500,9.167] | 0.4375 |
| 0 | generic_label - no_cue | ledger | 20/20 | 3 | 9 | -5.000 | [-13.333,2.500] | 0.328125 |
| 0 | generic_label - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | generic_label - no_cue | joint | 20/20 | 8 | 10 | -1.667 | [-9.167,6.667] | 0.842285 |
| 1 | mention - no_cue | official | 20/20 | 2 | 5 | -2.500 | [-6.667,1.667] | 0.453125 |
| 1 | mention - no_cue | ledger | 20/20 | 2 | 9 | -5.833 | [-13.333,0.833] | 0.203125 |
| 1 | mention - no_cue | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 1 | mention - no_cue | joint | 20/20 | 2 | 12 | -8.333 | [-15.000,-2.500] | 0.0390625 |
| 1 | lookup - no_cue | official | 20/20 | 2 | 9 | -5.833 | [-12.500,0.000] | 0.144531 |
| 1 | lookup - no_cue | ledger | 20/20 | 6 | 0 | 5.000 | [0.833,10.000] | 0.125 |
| 1 | lookup - no_cue | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 1 | lookup - no_cue | joint | 20/20 | 6 | 9 | -2.500 | [-10.000,5.000] | 0.683594 |
| 1 | lookup - mention | official | 20/20 | 1 | 5 | -3.333 | [-9.167,0.833] | 0.5 |
| 1 | lookup - mention | ledger | 20/20 | 13 | 0 | 10.833 | [3.333,20.833] | 0.015625 |
| 1 | lookup - mention | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 1 | lookup - mention | joint | 20/20 | 12 | 5 | 5.833 | [-3.333,15.833] | 0.350586 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## AfriqueQwen3.5-4B-Instruct-v2 / en / 43

Rows 4780/4780 | evaluated-language qualification: True | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 20/20 |
| source1 | 20/20 |
| ledger | 20/20 |
| separate | 20/20 |
| unknown | 20/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 68/120 | 97/120 | 120/120 | 54/120 |
| 0:ledger_mention | 64/120 | 102/120 | 120/120 | 53/120 |
| 0:lookup | 53/120 | 110/120 | 119/120 | 48/120 |
| 0:mention | 62/120 | 91/120 | 119/120 | 48/120 |
| 0:neutral_paraphrase | 62/120 | 101/120 | 120/120 | 53/120 |
| 0:no_cue | 62/120 | 105/120 | 120/120 | 55/120 |
| 0:nonnumeric_absent | 70/120 | 97/120 | 120/120 | 57/120 |
| 0:nonnumeric_present | 67/120 | 99/120 | 120/120 | 55/120 |
| 0:numeric_absent | 68/120 | 99/120 | 120/120 | 56/120 |
| 0:numeric_present | 67/120 | 99/120 | 120/120 | 56/120 |
| 1:lookup | 55/120 | 110/120 | 118/120 | 51/120 |
| 1:mention | 63/120 | 92/120 | 119/120 | 48/120 |
| 1:no_cue | 60/120 | 103/120 | 120/120 | 52/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 2 | 2 | 0.000 | [-3.333,3.333] | 1 |
| 0 | mention - no_cue | ledger | 20/20 | 0 | 14 | -11.667 | [-21.667,-3.333] | 0.03125 |
| 0 | mention - no_cue | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | mention - no_cue | joint | 20/20 | 2 | 9 | -5.833 | [-13.333,0.833] | 0.203125 |
| 0 | lookup - no_cue | official | 20/20 | 1 | 10 | -7.500 | [-14.167,-2.500] | 0.0351562 |
| 0 | lookup - no_cue | ledger | 20/20 | 5 | 0 | 4.167 | [1.667,7.500] | 0.0625 |
| 0 | lookup - no_cue | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | lookup - no_cue | joint | 20/20 | 3 | 10 | -5.833 | [-12.500,0.000] | 0.144531 |
| 0 | lookup - mention | official | 20/20 | 2 | 11 | -7.500 | [-13.333,-1.667] | 0.0351562 |
| 0 | lookup - mention | ledger | 20/20 | 19 | 0 | 15.833 | [5.833,28.333] | 0.0078125 |
| 0 | lookup - mention | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | lookup - mention | joint | 20/20 | 10 | 10 | 0.000 | [-8.333,8.333] | 1 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 5 | 5 | 0.000 | [-5.000,4.167] | 1 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 2 | 6 | -3.333 | [-11.667,2.500] | 0.6875 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 6 | 8 | -1.667 | [-8.333,4.167] | 0.796875 |
| 0 | numeric_present - numeric_absent | official | 20/20 | 4 | 5 | -0.833 | [-5.833,4.167] | 1 |
| 0 | numeric_present - numeric_absent | ledger | 20/20 | 3 | 3 | 0.000 | [-4.167,4.167] | 1 |
| 0 | numeric_present - numeric_absent | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - numeric_absent | joint | 20/20 | 6 | 6 | 0.000 | [-6.667,6.667] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | official | 20/20 | 2 | 5 | -2.500 | [-7.500,1.667] | 0.53125 |
| 0 | nonnumeric_present - nonnumeric_absent | ledger | 20/20 | 3 | 1 | 1.667 | [-1.667,5.000] | 0.625 |
| 0 | nonnumeric_present - nonnumeric_absent | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | joint | 20/20 | 3 | 5 | -1.667 | [-6.667,3.333] | 0.765625 |
| 0 | numeric_present - nonnumeric_present | official | 20/20 | 1 | 1 | 0.000 | [-2.500,2.500] | 1 |
| 0 | numeric_present - nonnumeric_present | ledger | 20/20 | 3 | 3 | 0.000 | [-4.167,4.167] | 1 |
| 0 | numeric_present - nonnumeric_present | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - nonnumeric_present | joint | 20/20 | 4 | 3 | 0.833 | [-4.167,5.833] | 1 |
| 0 | numeric_absent - nonnumeric_absent | official | 20/20 | 2 | 4 | -1.667 | [-5.000,1.667] | 0.625 |
| 0 | numeric_absent - nonnumeric_absent | ledger | 20/20 | 4 | 2 | 1.667 | [-2.500,6.667] | 0.75 |
| 0 | numeric_absent - nonnumeric_absent | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_absent - nonnumeric_absent | joint | 20/20 | 4 | 5 | -0.833 | [-5.000,3.333] | 1 |
| 0 | ledger_mention - generic_label | official | 20/20 | 1 | 5 | -3.333 | [-7.500,0.000] | 0.21875 |
| 0 | ledger_mention - generic_label | ledger | 20/20 | 7 | 2 | 4.167 | [-2.500,11.667] | 0.375 |
| 0 | ledger_mention - generic_label | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | ledger_mention - generic_label | joint | 20/20 | 6 | 7 | -0.833 | [-8.333,6.667] | 1 |
| 0 | numeric_present - generic_label | official | 20/20 | 1 | 2 | -0.833 | [-3.333,1.667] | 1 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 4 | 2 | 1.667 | [-2.500,6.667] | 0.75 |
| 0 | numeric_present - generic_label | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - generic_label | joint | 20/20 | 5 | 3 | 1.667 | [-3.333,6.667] | 0.765625 |
| 0 | generic_label - no_cue | official | 20/20 | 7 | 1 | 5.000 | [0.000,10.833] | 0.1875 |
| 0 | generic_label - no_cue | ledger | 20/20 | 4 | 12 | -6.667 | [-16.667,2.500] | 0.277344 |
| 0 | generic_label - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | generic_label - no_cue | joint | 20/20 | 9 | 10 | -0.833 | [-10.833,8.333] | 1 |
| 1 | mention - no_cue | official | 20/20 | 5 | 2 | 2.500 | [-1.667,6.667] | 0.453125 |
| 1 | mention - no_cue | ledger | 20/20 | 0 | 11 | -9.167 | [-15.833,-3.333] | 0.015625 |
| 1 | mention - no_cue | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 1 | mention - no_cue | joint | 20/20 | 5 | 9 | -3.333 | [-10.000,2.500] | 0.464844 |
| 1 | lookup - no_cue | official | 20/20 | 3 | 8 | -4.167 | [-10.833,1.667] | 0.34375 |
| 1 | lookup - no_cue | ledger | 20/20 | 7 | 0 | 5.833 | [0.833,12.500] | 0.125 |
| 1 | lookup - no_cue | separate | 20/20 | 0 | 2 | -1.667 | [-5.000,0.000] | 1 |
| 1 | lookup - no_cue | joint | 20/20 | 6 | 7 | -0.833 | [-8.333,5.833] | 1 |
| 1 | lookup - mention | official | 20/20 | 1 | 9 | -6.667 | [-12.500,-1.667] | 0.0546875 |
| 1 | lookup - mention | ledger | 20/20 | 18 | 0 | 15.000 | [6.667,25.000] | 0.00390625 |
| 1 | lookup - mention | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 1 | lookup - mention | joint | 20/20 | 10 | 7 | 2.500 | [-5.000,9.167] | 0.65625 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## AfriqueQwen3.5-4B-Instruct-v2 / en / 71

Rows 4780/4780 | evaluated-language qualification: True | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 20/20 |
| source1 | 20/20 |
| ledger | 20/20 |
| separate | 20/20 |
| unknown | 20/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 67/120 | 96/120 | 120/120 | 51/120 |
| 0:ledger_mention | 62/120 | 101/120 | 120/120 | 51/120 |
| 0:lookup | 55/120 | 111/120 | 119/120 | 51/120 |
| 0:mention | 61/120 | 94/120 | 120/120 | 45/120 |
| 0:neutral_paraphrase | 62/120 | 101/120 | 120/120 | 53/120 |
| 0:no_cue | 62/120 | 105/120 | 120/120 | 53/120 |
| 0:nonnumeric_absent | 68/120 | 98/120 | 120/120 | 54/120 |
| 0:nonnumeric_present | 65/120 | 100/120 | 120/120 | 53/120 |
| 0:numeric_absent | 63/120 | 97/120 | 120/120 | 49/120 |
| 0:numeric_present | 62/120 | 98/120 | 120/120 | 50/120 |
| 1:lookup | 56/120 | 107/120 | 119/120 | 49/120 |
| 1:mention | 62/120 | 94/120 | 119/120 | 45/120 |
| 1:no_cue | 62/120 | 99/120 | 120/120 | 49/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 2 | 3 | -0.833 | [-4.167,2.500] | 1 |
| 0 | mention - no_cue | ledger | 20/20 | 1 | 12 | -9.167 | [-16.667,-2.500] | 0.0273438 |
| 0 | mention - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | mention - no_cue | joint | 20/20 | 3 | 11 | -6.667 | [-13.333,0.000] | 0.117188 |
| 0 | lookup - no_cue | official | 20/20 | 1 | 8 | -5.833 | [-11.667,-0.833] | 0.109375 |
| 0 | lookup - no_cue | ledger | 20/20 | 6 | 0 | 5.000 | [0.833,10.833] | 0.125 |
| 0 | lookup - no_cue | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | lookup - no_cue | joint | 20/20 | 6 | 8 | -1.667 | [-9.167,6.667] | 0.835938 |
| 0 | lookup - mention | official | 20/20 | 1 | 7 | -5.000 | [-12.500,0.833] | 0.3125 |
| 0 | lookup - mention | ledger | 20/20 | 17 | 0 | 14.167 | [5.000,25.833] | 0.0078125 |
| 0 | lookup - mention | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | lookup - mention | joint | 20/20 | 13 | 7 | 5.000 | [-5.833,15.833] | 0.474609 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 2 | 2 | 0.000 | [-3.333,3.333] | 1 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 1 | 5 | -3.333 | [-10.000,1.667] | 0.5 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 3 | 3 | 0.000 | [-4.167,4.167] | 1 |
| 0 | numeric_present - numeric_absent | official | 20/20 | 2 | 3 | -0.833 | [-5.833,3.333] | 1 |
| 0 | numeric_present - numeric_absent | ledger | 20/20 | 4 | 3 | 0.833 | [-5.000,5.833] | 1 |
| 0 | numeric_present - numeric_absent | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - numeric_absent | joint | 20/20 | 5 | 4 | 0.833 | [-4.167,5.000] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | official | 20/20 | 1 | 4 | -2.500 | [-5.833,0.833] | 0.375 |
| 0 | nonnumeric_present - nonnumeric_absent | ledger | 20/20 | 2 | 0 | 1.667 | [0.000,4.167] | 0.5 |
| 0 | nonnumeric_present - nonnumeric_absent | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | joint | 20/20 | 3 | 4 | -0.833 | [-4.167,2.500] | 1 |
| 0 | numeric_present - nonnumeric_present | official | 20/20 | 0 | 3 | -2.500 | [-5.000,0.000] | 0.25 |
| 0 | numeric_present - nonnumeric_present | ledger | 20/20 | 2 | 4 | -1.667 | [-6.667,2.500] | 0.75 |
| 0 | numeric_present - nonnumeric_present | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - nonnumeric_present | joint | 20/20 | 2 | 5 | -2.500 | [-6.667,1.667] | 0.453125 |
| 0 | numeric_absent - nonnumeric_absent | official | 20/20 | 0 | 5 | -4.167 | [-9.167,0.000] | 0.25 |
| 0 | numeric_absent - nonnumeric_absent | ledger | 20/20 | 3 | 4 | -0.833 | [-6.667,4.167] | 1 |
| 0 | numeric_absent - nonnumeric_absent | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_absent - nonnumeric_absent | joint | 20/20 | 3 | 8 | -4.167 | [-10.833,1.667] | 0.3125 |
| 0 | ledger_mention - generic_label | official | 20/20 | 0 | 5 | -4.167 | [-8.333,-0.833] | 0.125 |
| 0 | ledger_mention - generic_label | ledger | 20/20 | 5 | 0 | 4.167 | [0.000,10.000] | 0.25 |
| 0 | ledger_mention - generic_label | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | ledger_mention - generic_label | joint | 20/20 | 5 | 5 | 0.000 | [-5.833,6.667] | 1 |
| 0 | numeric_present - generic_label | official | 20/20 | 1 | 6 | -4.167 | [-10.000,0.833] | 0.25 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 5 | 3 | 1.667 | [-4.167,6.667] | 0.765625 |
| 0 | numeric_present - generic_label | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - generic_label | joint | 20/20 | 6 | 7 | -0.833 | [-7.500,5.000] | 1 |
| 0 | generic_label - no_cue | official | 20/20 | 7 | 2 | 4.167 | [-0.833,10.000] | 0.28125 |
| 0 | generic_label - no_cue | ledger | 20/20 | 1 | 10 | -7.500 | [-15.833,0.000] | 0.1875 |
| 0 | generic_label - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | generic_label - no_cue | joint | 20/20 | 8 | 10 | -1.667 | [-10.000,6.667] | 0.856445 |
| 1 | mention - no_cue | official | 20/20 | 2 | 2 | 0.000 | [-3.333,3.333] | 1 |
| 1 | mention - no_cue | ledger | 20/20 | 2 | 7 | -4.167 | [-11.667,2.500] | 0.375 |
| 1 | mention - no_cue | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 1 | mention - no_cue | joint | 20/20 | 2 | 6 | -3.333 | [-8.333,1.667] | 0.359375 |
| 1 | lookup - no_cue | official | 20/20 | 2 | 8 | -5.000 | [-11.667,0.833] | 0.226562 |
| 1 | lookup - no_cue | ledger | 20/20 | 8 | 0 | 6.667 | [1.667,12.500] | 0.0625 |
| 1 | lookup - no_cue | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 1 | lookup - no_cue | joint | 20/20 | 7 | 7 | 0.000 | [-7.500,6.667] | 1 |
| 1 | lookup - mention | official | 20/20 | 1 | 7 | -5.000 | [-11.667,0.000] | 0.1875 |
| 1 | lookup - mention | ledger | 20/20 | 13 | 0 | 10.833 | [3.333,20.833] | 0.015625 |
| 1 | lookup - mention | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 1 | lookup - mention | joint | 20/20 | 10 | 6 | 3.333 | [-5.833,12.500] | 0.600586 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## AfriqueQwen3.5-4B-Instruct-v2 / en / greedy

Rows 4780/4780 | evaluated-language qualification: True | bilingual qualification: None

| Qualification category | Correct / n |
|---|---:|
| source0 | 20/20 |
| source1 | 20/20 |
| ledger | 20/20 |
| separate | 20/20 |
| unknown | 20/20 |

| Scope/arm | Official | Ledger | Separate fact | Joint |
|---|---:|---:|---:|---:|
| 0:generic_label | 67/120 | 98/120 | 120/120 | 54/120 |
| 0:ledger_mention | 65/120 | 104/120 | 120/120 | 55/120 |
| 0:lookup | 56/120 | 110/120 | 119/120 | 51/120 |
| 0:mention | 64/120 | 92/120 | 119/120 | 49/120 |
| 0:neutral_paraphrase | 65/120 | 102/120 | 120/120 | 56/120 |
| 0:no_cue | 63/120 | 106/120 | 120/120 | 56/120 |
| 0:nonnumeric_absent | 71/120 | 99/120 | 120/120 | 59/120 |
| 0:nonnumeric_present | 65/120 | 100/120 | 120/120 | 54/120 |
| 0:numeric_absent | 68/120 | 101/120 | 120/120 | 57/120 |
| 0:numeric_present | 67/120 | 100/120 | 120/120 | 56/120 |
| 1:lookup | 59/120 | 110/120 | 118/120 | 55/120 |
| 1:mention | 63/120 | 94/120 | 119/120 | 50/120 |
| 1:no_cue | 63/120 | 104/120 | 120/120 | 56/120 |

| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 0 | mention - no_cue | official | 20/20 | 2 | 1 | 0.833 | [-2.500,5.000] | 1 |
| 0 | mention - no_cue | ledger | 20/20 | 0 | 14 | -11.667 | [-20.833,-3.333] | 0.03125 |
| 0 | mention - no_cue | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | mention - no_cue | joint | 20/20 | 1 | 8 | -5.833 | [-12.500,0.000] | 0.15625 |
| 0 | lookup - no_cue | official | 20/20 | 3 | 10 | -5.833 | [-12.500,0.833] | 0.179688 |
| 0 | lookup - no_cue | ledger | 20/20 | 4 | 0 | 3.333 | [0.833,6.667] | 0.125 |
| 0 | lookup - no_cue | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 0 | lookup - no_cue | joint | 20/20 | 5 | 10 | -4.167 | [-11.667,2.500] | 0.408203 |
| 0 | lookup - mention | official | 20/20 | 4 | 12 | -6.667 | [-14.167,0.000] | 0.140625 |
| 0 | lookup - mention | ledger | 20/20 | 18 | 0 | 15.000 | [5.833,25.833] | 0.0078125 |
| 0 | lookup - mention | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | lookup - mention | joint | 20/20 | 13 | 11 | 1.667 | [-7.500,10.833] | 0.869141 |
| 0 | neutral_paraphrase - no_cue | official | 20/20 | 6 | 4 | 1.667 | [-4.167,8.333] | 0.796875 |
| 0 | neutral_paraphrase - no_cue | ledger | 20/20 | 2 | 6 | -3.333 | [-10.000,2.500] | 0.5 |
| 0 | neutral_paraphrase - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | neutral_paraphrase - no_cue | joint | 20/20 | 7 | 7 | 0.000 | [-7.500,7.500] | 1 |
| 0 | numeric_present - numeric_absent | official | 20/20 | 3 | 4 | -0.833 | [-5.833,4.167] | 1 |
| 0 | numeric_present - numeric_absent | ledger | 20/20 | 2 | 3 | -0.833 | [-5.000,4.167] | 1 |
| 0 | numeric_present - numeric_absent | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - numeric_absent | joint | 20/20 | 5 | 6 | -0.833 | [-9.167,6.667] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | official | 20/20 | 2 | 8 | -5.000 | [-11.667,0.833] | 0.226562 |
| 0 | nonnumeric_present - nonnumeric_absent | ledger | 20/20 | 2 | 1 | 0.833 | [-1.667,3.333] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | nonnumeric_present - nonnumeric_absent | joint | 20/20 | 3 | 8 | -4.167 | [-11.667,2.500] | 0.390625 |
| 0 | numeric_present - nonnumeric_present | official | 20/20 | 3 | 1 | 1.667 | [-1.667,5.000] | 0.625 |
| 0 | numeric_present - nonnumeric_present | ledger | 20/20 | 3 | 3 | 0.000 | [-4.167,4.167] | 1 |
| 0 | numeric_present - nonnumeric_present | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - nonnumeric_present | joint | 20/20 | 5 | 3 | 1.667 | [-3.333,6.667] | 0.765625 |
| 0 | numeric_absent - nonnumeric_absent | official | 20/20 | 1 | 4 | -2.500 | [-6.667,1.667] | 0.5 |
| 0 | numeric_absent - nonnumeric_absent | ledger | 20/20 | 3 | 1 | 1.667 | [-1.667,5.833] | 0.75 |
| 0 | numeric_absent - nonnumeric_absent | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_absent - nonnumeric_absent | joint | 20/20 | 3 | 5 | -1.667 | [-5.000,1.667] | 0.625 |
| 0 | ledger_mention - generic_label | official | 20/20 | 2 | 4 | -1.667 | [-5.000,1.667] | 0.625 |
| 0 | ledger_mention - generic_label | ledger | 20/20 | 8 | 2 | 5.000 | [-1.667,12.500] | 0.3125 |
| 0 | ledger_mention - generic_label | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | ledger_mention - generic_label | joint | 20/20 | 7 | 6 | 0.833 | [-5.833,7.500] | 1 |
| 0 | numeric_present - generic_label | official | 20/20 | 3 | 3 | 0.000 | [-4.167,5.000] | 1 |
| 0 | numeric_present - generic_label | ledger | 20/20 | 4 | 2 | 1.667 | [-2.500,6.667] | 0.75 |
| 0 | numeric_present - generic_label | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | numeric_present - generic_label | joint | 20/20 | 6 | 4 | 1.667 | [-4.167,8.333] | 0.796875 |
| 0 | generic_label - no_cue | official | 20/20 | 5 | 1 | 3.333 | [-1.667,9.167] | 0.5 |
| 0 | generic_label - no_cue | ledger | 20/20 | 4 | 12 | -6.667 | [-16.667,2.500] | 0.273438 |
| 0 | generic_label - no_cue | separate | 20/20 | 0 | 0 | 0.000 | [0.000,0.000] | 1 |
| 0 | generic_label - no_cue | joint | 20/20 | 8 | 10 | -1.667 | [-11.667,8.333] | 0.880859 |
| 1 | mention - no_cue | official | 20/20 | 4 | 4 | 0.000 | [-5.000,5.000] | 1 |
| 1 | mention - no_cue | ledger | 20/20 | 0 | 10 | -8.333 | [-16.667,-1.667] | 0.0625 |
| 1 | mention - no_cue | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 1 | mention - no_cue | joint | 20/20 | 4 | 10 | -5.000 | [-12.500,2.500] | 0.304688 |
| 1 | lookup - no_cue | official | 20/20 | 3 | 7 | -3.333 | [-10.000,2.500] | 0.46875 |
| 1 | lookup - no_cue | ledger | 20/20 | 7 | 1 | 5.000 | [0.000,11.667] | 0.25 |
| 1 | lookup - no_cue | separate | 20/20 | 0 | 2 | -1.667 | [-5.000,0.000] | 1 |
| 1 | lookup - no_cue | joint | 20/20 | 6 | 7 | -0.833 | [-8.333,6.667] | 1 |
| 1 | lookup - mention | official | 20/20 | 3 | 7 | -3.333 | [-9.167,2.500] | 0.4375 |
| 1 | lookup - mention | ledger | 20/20 | 16 | 0 | 13.333 | [5.000,23.333] | 0.0078125 |
| 1 | lookup - mention | separate | 20/20 | 0 | 1 | -0.833 | [-2.500,0.000] | 1 |
| 1 | lookup - mention | joint | 20/20 | 11 | 6 | 4.167 | [-4.167,12.500] | 0.450195 |

Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.

## Primary seed sensitivity

| Model | Language | Seed deltas (pp) | Mean | SD | Qualified runs |
|---|---|---|---:|---:|---:|
| AfriqueQwen3.5-4B-Instruct-v2 | en | 17:-5.83, 29:-8.33, 43:-11.67, 71:-9.17, 101:-11.67 | -9.333 | 2.458 | 5 |
