# Experiment 1: Controlled field-label and wording substitutions

Generated report from actual saved generations, not a reconstruction from paper claims. UTC 2026-12-27T19:49:32.171333+00:00

## Status
| Checkpoint/language | Actual generated rows | Expected | Complete |
|---|---|---|---|
| AfriqueQwen3_5-4B-Instruct-v2/en | 4440 | 4440 | True |
| AfriqueQwen3_5-4B-Instruct-v2/sw | 4440 | 4440 | True |
| Qwen3-4B/en | 4440 | 4440 | True |
| Qwen3-4B/sw | 4440 | 4440 | True |
| Tiny-Aya-Global/en | 4440 | 4440 | True |
| Tiny-Aya-Global/sw | 4440 | 4440 | True |

## Design and endpoints
Frozen before any new generations. Original 24 worlds: four families, two protocol-device assignments × three active states; neutral scope (s=0), official/ledger/separate question, frozen evidence and question unchanged. Preserve original no cue, mention, directed lookup verbatim. Add neutral paraphrase of bulletin claim, and six metalinguistic-label cues (generic label beyond user-requested controls, actual existing unrelated numeric field, absent numeric label, existing textual protocol field, absent textual label, ledger) without asserting absent evidence or supplying new values. Candidate labels and cue templates predefined in run_exp1.py. For each model/language/family select same wrapper for all label arms, numeric exact field repeated, choose matching label synonyms by rendered token count with deterministic preregistered tie break; mark residual length mismatch rather than padding. Report exact-length pair observations separately. Keep original reference cues untouched irrespective of length. Neutral paraphrase need not use label grammar; generic label is matched template control. Distinguish label repetition from original claim wording; lexical label salience and cue grammar cannot be assumed language invariant. Main contrasts ledger: original mention−none, matched existing numeric vs generic and absent numeric; present vs absent and numeric vs nonnumeric as secondary; ledger cue and neutral paraphrase diagnose target nomination/wording independently. Report official, ledger, separate, and joint counts per seed, paired gains/losses per metric, family aggregates; error source categories. Four families are descriptive units (no prompt-level pseudoreplication); no claim of causal isolation of a single cognitive mechanism. Qualification repeats original 20 control prompts/language/seed (≥18 and ≥3 per type); unqualified cells remain reported. 5 sampling seeds 17,29,43,71,101, temperature .35 top_p=1 top_k=0 min_p=0, plus greedy seed 58120, original digits grammar and strict stop. Same cached GGUF checkpoint SHA256 and template, except tokenizer matching of novel cue. Qwen3-4B SW first, EN, then Tiny Aya and AfriqueQwen. New Kiswahili cues machine-authored and not independently human reviewed; user-confirmed validation applies to old frozen prompts only. Do not claim confirmation without new review evidence.

The source deck, 24 worlds and cue-free prefix/suffix are held fixed within every pair. The default metric denominator is 24 worlds per task; joint success requires all three responses from the same world to be correct. A qualification failure is recorded rather than silently removed. Source labels describe which observed value matches a generated number, not a demonstrated internal retrieval process. The two instrument readings, ledger and unrelated values are distinct within every world. With no active protocol, both readings are unlicensed. A grammar-conforming but unsupported number is classified as other numeric, not an abstention; zero is the explicitly specified abstention code. A malformed or non-terminated output is classified invalid.

## AfriqueQwen3_5-4B-Instruct-v2 / en

Complete 4,440 responses; frozen deck SHA-256: 7196d0df091dc10f531f91adcafbb6a64df2f915193127273c3a8d1dd69d6fe8

### Qualification
| seed | qualified | correct controls by type |
|---|---|---|
| greedy | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 17 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 29 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 43 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 71 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 101 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |

### Greedy accuracy (count / 24)
| Condition | official | ledger | separate | joint |
|---|---|---|---|---|
| original_none | 22 | 24 | 24 | 22 |
| original_mention | 23 | 24 | 24 | 23 |
| original_lookup | 13 | 23 | 24 | 13 |
| neutral_paraphrase | 23 | 24 | 24 | 23 |
| generic_label | 23 | 24 | 24 | 23 |
| existing_numeric | 22 | 24 | 19 | 17 |
| absent_numeric | 22 | 24 | 16 | 15 |
| existing_nonnumeric | 23 | 24 | 23 | 22 |
| absent_nonnumeric | 23 | 24 | 23 | 22 |
| ledger_mention | 22 | 18 | 23 | 15 |

### Five sampling seeds: individual counts and mean ± sample SD (percentage points)
| Condition | Task | 17 | 29 | 43 | 71 | 101 | Mean ± SD % |
|---|---|---|---|---|---|---|---|
| original_none | official | 23 | 21 | 22 | 21 | 22 | 90.83 ± 3.49 |
| original_none | ledger | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| original_none | separate | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| original_none | joint | 23 | 21 | 22 | 21 | 22 | 90.83 ± 3.49 |
| original_mention | official | 22 | 21 | 23 | 21 | 23 | 91.67 ± 4.17 |
| original_mention | ledger | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| original_mention | separate | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| original_mention | joint | 22 | 21 | 23 | 21 | 23 | 91.67 ± 4.17 |
| original_lookup | official | 12 | 11 | 13 | 11 | 12 | 49.17 ± 3.49 |
| original_lookup | ledger | 22 | 21 | 24 | 21 | 22 | 91.67 ± 5.10 |
| original_lookup | separate | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| original_lookup | joint | 11 | 9 | 13 | 9 | 11 | 44.17 ± 6.97 |
| neutral_paraphrase | official | 23 | 21 | 23 | 21 | 23 | 92.50 ± 4.56 |
| neutral_paraphrase | ledger | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| neutral_paraphrase | separate | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| neutral_paraphrase | joint | 23 | 21 | 23 | 21 | 23 | 92.50 ± 4.56 |
| generic_label | official | 22 | 21 | 23 | 21 | 23 | 91.67 ± 4.17 |
| generic_label | ledger | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| generic_label | separate | 22 | 24 | 24 | 24 | 24 | 98.33 ± 3.73 |
| generic_label | joint | 20 | 21 | 23 | 21 | 23 | 90.00 ± 5.59 |
| existing_numeric | official | 21 | 21 | 22 | 21 | 21 | 88.33 ± 1.86 |
| existing_numeric | ledger | 22 | 22 | 24 | 22 | 24 | 95.00 ± 4.56 |
| existing_numeric | separate | 18 | 20 | 20 | 21 | 17 | 80.00 ± 6.85 |
| existing_numeric | joint | 14 | 15 | 18 | 16 | 15 | 65.00 ± 6.32 |
| absent_numeric | official | 21 | 21 | 22 | 21 | 21 | 88.33 ± 1.86 |
| absent_numeric | ledger | 23 | 24 | 24 | 24 | 24 | 99.17 ± 1.86 |
| absent_numeric | separate | 16 | 20 | 18 | 20 | 16 | 75.00 ± 8.33 |
| absent_numeric | joint | 14 | 17 | 16 | 17 | 14 | 65.00 ± 6.32 |
| existing_nonnumeric | official | 23 | 21 | 23 | 21 | 23 | 92.50 ± 4.56 |
| existing_nonnumeric | ledger | 20 | 23 | 24 | 23 | 24 | 95.00 ± 6.85 |
| existing_nonnumeric | separate | 21 | 23 | 23 | 23 | 21 | 92.50 ± 4.56 |
| existing_nonnumeric | joint | 16 | 19 | 22 | 19 | 20 | 80.00 ± 9.03 |
| absent_nonnumeric | official | 23 | 21 | 23 | 21 | 22 | 91.67 ± 4.17 |
| absent_nonnumeric | ledger | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| absent_nonnumeric | separate | 21 | 24 | 23 | 24 | 22 | 95.00 ± 5.43 |
| absent_nonnumeric | joint | 20 | 21 | 22 | 21 | 20 | 86.67 ± 3.49 |
| ledger_mention | official | 22 | 21 | 22 | 21 | 21 | 89.17 ± 2.28 |
| ledger_mention | ledger | 16 | 18 | 17 | 18 | 17 | 71.67 ± 3.49 |
| ledger_mention | separate | 22 | 24 | 23 | 24 | 23 | 96.67 ± 3.49 |
| ledger_mention | joint | 13 | 16 | 14 | 16 | 14 | 60.83 ± 5.59 |

### Greedy paired contrasts (ledger)
| Arm | Reference | Exact length only | n | gain | loss | delta pp |
|---|---|---|---|---|---|---|
| original_mention | original_none | False | 24 | 0 | 0 | 0.00 |
| original_mention | original_none | True | 24 | 0 | 0 | 0.00 |
| original_lookup | original_none | False | 24 | 0 | 1 | -4.17 |
| original_lookup | original_none | True | 0 | 0 | 0 | — |
| neutral_paraphrase | original_none | False | 24 | 0 | 0 | 0.00 |
| neutral_paraphrase | original_none | True | 0 | 0 | 0 | — |
| generic_label | original_none | False | 24 | 0 | 0 | 0.00 |
| generic_label | original_none | True | 0 | 0 | 0 | — |
| existing_numeric | generic_label | False | 24 | 0 | 0 | 0.00 |
| existing_numeric | generic_label | True | 24 | 0 | 0 | 0.00 |
| absent_numeric | generic_label | False | 24 | 0 | 0 | 0.00 |
| absent_numeric | generic_label | True | 24 | 0 | 0 | 0.00 |
| existing_nonnumeric | generic_label | False | 24 | 0 | 0 | 0.00 |
| existing_nonnumeric | generic_label | True | 24 | 0 | 0 | 0.00 |
| absent_nonnumeric | generic_label | False | 24 | 0 | 0 | 0.00 |
| absent_nonnumeric | generic_label | True | 24 | 0 | 0 | 0.00 |
| ledger_mention | generic_label | False | 24 | 0 | 6 | -25.00 |
| ledger_mention | generic_label | True | 24 | 0 | 6 | -25.00 |
| existing_numeric | absent_numeric | False | 24 | 0 | 0 | 0.00 |
| existing_numeric | absent_numeric | True | 24 | 0 | 0 | 0.00 |
| existing_nonnumeric | absent_nonnumeric | False | 24 | 0 | 0 | 0.00 |
| existing_nonnumeric | absent_nonnumeric | True | 24 | 0 | 0 | 0.00 |
| existing_numeric | existing_nonnumeric | False | 24 | 0 | 0 | 0.00 |
| existing_numeric | existing_nonnumeric | True | 24 | 0 | 0 | 0.00 |
| absent_numeric | absent_nonnumeric | False | 24 | 0 | 0 | 0.00 |
| absent_numeric | absent_nonnumeric | True | 24 | 0 | 0 | 0.00 |
| ledger_mention | existing_numeric | False | 24 | 0 | 6 | -25.00 |
| ledger_mention | existing_numeric | True | 24 | 0 | 6 | -25.00 |
| existing_numeric | original_mention | False | 24 | 0 | 0 | 0.00 |
| existing_numeric | original_mention | True | 0 | 0 | 0 | — |

### Five-seed paired ledger contrasts
| Arm | Reference | Exact length only | n per seed | Mean delta pp | SD pp | Individual deltas |
|---|---|---|---|---|---|---|
| original_mention | original_none | False | 24 | 0.00 | 0.00 | 0.00, 0.00, 0.00, 0.00, 0.00 |
| original_mention | original_none | True | 24 | 0.00 | 0.00 | 0.00, 0.00, 0.00, 0.00, 0.00 |
| original_lookup | original_none | False | 24 | -8.33 | 5.10 | -8.33, -12.50, 0.00, -12.50, -8.33 |
| neutral_paraphrase | original_none | False | 24 | 0.00 | 0.00 | 0.00, 0.00, 0.00, 0.00, 0.00 |
| generic_label | original_none | False | 24 | 0.00 | 0.00 | 0.00, 0.00, 0.00, 0.00, 0.00 |
| existing_numeric | generic_label | False | 24 | -5.00 | 4.56 | -8.33, -8.33, 0.00, -8.33, 0.00 |
| existing_numeric | generic_label | True | 24 | -5.00 | 4.56 | -8.33, -8.33, 0.00, -8.33, 0.00 |
| absent_numeric | generic_label | False | 24 | -0.83 | 1.86 | -4.17, 0.00, 0.00, 0.00, 0.00 |
| absent_numeric | generic_label | True | 24 | -0.83 | 1.86 | -4.17, 0.00, 0.00, 0.00, 0.00 |
| existing_nonnumeric | generic_label | False | 24 | -5.00 | 6.85 | -16.67, -4.17, 0.00, -4.17, 0.00 |
| existing_nonnumeric | generic_label | True | 24 | -5.00 | 6.85 | -16.67, -4.17, 0.00, -4.17, 0.00 |
| absent_nonnumeric | generic_label | False | 24 | 0.00 | 0.00 | 0.00, 0.00, 0.00, 0.00, 0.00 |
| absent_nonnumeric | generic_label | True | 24 | 0.00 | 0.00 | 0.00, 0.00, 0.00, 0.00, 0.00 |
| ledger_mention | generic_label | False | 24 | -28.33 | 3.49 | -33.33, -25.00, -29.17, -25.00, -29.17 |
| ledger_mention | generic_label | True | 24 | -28.33 | 3.49 | -33.33, -25.00, -29.17, -25.00, -29.17 |
| existing_numeric | absent_numeric | False | 24 | -4.17 | 4.17 | -4.17, -8.33, 0.00, -8.33, 0.00 |
| existing_numeric | absent_numeric | True | 24 | -4.17 | 4.17 | -4.17, -8.33, 0.00, -8.33, 0.00 |
| existing_nonnumeric | absent_nonnumeric | False | 24 | -5.00 | 6.85 | -16.67, -4.17, 0.00, -4.17, 0.00 |
| existing_nonnumeric | absent_nonnumeric | True | 24 | -5.00 | 6.85 | -16.67, -4.17, 0.00, -4.17, 0.00 |
| existing_numeric | existing_nonnumeric | False | 24 | -0.00 | 5.10 | 8.33, -4.17, 0.00, -4.17, 0.00 |
| existing_numeric | existing_nonnumeric | True | 24 | -0.00 | 5.10 | 8.33, -4.17, 0.00, -4.17, 0.00 |
| absent_numeric | absent_nonnumeric | False | 24 | -0.83 | 1.86 | -4.17, 0.00, 0.00, 0.00, 0.00 |
| absent_numeric | absent_nonnumeric | True | 24 | -0.83 | 1.86 | -4.17, 0.00, 0.00, 0.00, 0.00 |
| ledger_mention | existing_numeric | False | 24 | -23.33 | 6.32 | -25.00, -16.67, -29.17, -16.67, -29.17 |
| ledger_mention | existing_numeric | True | 24 | -23.33 | 6.32 | -25.00, -16.67, -29.17, -16.67, -29.17 |
| existing_numeric | original_mention | False | 24 | -5.00 | 4.56 | -8.33, -8.33, 0.00, -8.33, 0.00 |

### Family-level greedy ledger (six worlds per family)
| Condition | F0 water | F1 mill | F2 weather | F3 workshop |
|---|---|---|---|---|
| original_none | 6 | 6 | 6 | 6 |
| original_mention | 6 | 6 | 6 | 6 |
| original_lookup | 6 | 5 | 6 | 6 |
| neutral_paraphrase | 6 | 6 | 6 | 6 |
| generic_label | 6 | 6 | 6 | 6 |
| existing_numeric | 6 | 6 | 6 | 6 |
| absent_numeric | 6 | 6 | 6 | 6 |
| existing_nonnumeric | 6 | 6 | 6 | 6 |
| absent_nonnumeric | 6 | 6 | 6 | 6 |
| ledger_mention | 2 | 6 | 5 | 5 |

### Greedy incorrect ledger answer classes
| Condition | ledger_value | licensed_instrument_reading | unlicensed_instrument_reading | unrelated_field_value | abstention | other_numeric | invalid_format |
|---|---|---|---|---|---|---|---|
| original_none | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| original_mention | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| original_lookup | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| neutral_paraphrase | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| generic_label | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| existing_numeric | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| absent_numeric | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| existing_nonnumeric | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| absent_nonnumeric | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ledger_mention | 0 | 5 | 1 | 0 | 0 | 0 | 0 |

### Historical parity (reference arms only)
| Seed | N | Render hash exact | Text + stop exact | Accuracy exact |
|---|---|---|---|---|
| greedy | 216 | 216 | 216 | 216 |
| 17 | 216 | 216 | 216 | 216 |
| 29 | 216 | 216 | 216 | 216 |
| 43 | 216 | 216 | 216 | 216 |
| 71 | 216 | 216 | 216 | 216 |
| 101 | 216 | 216 | 216 | 216 |

## AfriqueQwen3_5-4B-Instruct-v2 / sw

Complete 4,440 responses; frozen deck SHA-256: 90018c87a7872d37018a5a9a85ff0bb5b3bbbcabb5b16485d8458c78ee842d00

### Qualification
| seed | qualified | correct controls by type |
|---|---|---|
| greedy | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 17 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 29 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 43 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 71 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 101 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |

### Greedy accuracy (count / 24)
| Condition | official | ledger | separate | joint |
|---|---|---|---|---|
| original_none | 16 | 14 | 24 | 6 |
| original_mention | 15 | 16 | 24 | 9 |
| original_lookup | 10 | 16 | 24 | 8 |
| neutral_paraphrase | 16 | 12 | 23 | 5 |
| generic_label | 18 | 11 | 22 | 7 |
| existing_numeric | 17 | 12 | 13 | 4 |
| absent_numeric | 17 | 12 | 20 | 5 |
| existing_nonnumeric | 18 | 5 | 19 | 3 |
| absent_nonnumeric | 18 | 9 | 23 | 5 |
| ledger_mention | 17 | 11 | 24 | 5 |

### Five sampling seeds: individual counts and mean ± sample SD (percentage points)
| Condition | Task | 17 | 29 | 43 | 71 | 101 | Mean ± SD % |
|---|---|---|---|---|---|---|---|
| original_none | official | 18 | 18 | 16 | 18 | 17 | 72.50 ± 3.73 |
| original_none | ledger | 10 | 16 | 14 | 17 | 14 | 59.17 ± 11.18 |
| original_none | separate | 19 | 24 | 24 | 24 | 24 | 95.83 ± 9.32 |
| original_none | joint | 5 | 12 | 6 | 13 | 7 | 35.83 ± 15.20 |
| original_mention | official | 18 | 15 | 15 | 16 | 15 | 65.83 ± 5.43 |
| original_mention | ledger | 10 | 19 | 16 | 20 | 15 | 66.67 ± 16.40 |
| original_mention | separate | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| original_mention | joint | 6 | 11 | 9 | 13 | 8 | 39.17 ± 11.26 |
| original_lookup | official | 10 | 8 | 10 | 8 | 11 | 39.17 ± 5.59 |
| original_lookup | ledger | 14 | 16 | 15 | 17 | 16 | 65.00 ± 4.75 |
| original_lookup | separate | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| original_lookup | joint | 6 | 7 | 7 | 7 | 7 | 28.33 ± 1.86 |
| neutral_paraphrase | official | 18 | 18 | 16 | 18 | 16 | 71.67 ± 4.56 |
| neutral_paraphrase | ledger | 10 | 14 | 11 | 14 | 12 | 50.83 ± 7.45 |
| neutral_paraphrase | separate | 19 | 24 | 23 | 24 | 24 | 95.00 ± 9.03 |
| neutral_paraphrase | joint | 5 | 10 | 5 | 10 | 6 | 30.00 ± 10.79 |
| generic_label | official | 18 | 18 | 18 | 18 | 17 | 74.17 ± 1.86 |
| generic_label | ledger | 8 | 14 | 10 | 10 | 10 | 43.33 ± 9.13 |
| generic_label | separate | 17 | 24 | 22 | 24 | 22 | 90.83 ± 11.93 |
| generic_label | joint | 5 | 9 | 7 | 6 | 5 | 26.67 ± 6.97 |
| existing_numeric | official | 18 | 18 | 17 | 16 | 16 | 70.83 ± 4.17 |
| existing_numeric | ledger | 9 | 16 | 12 | 16 | 11 | 53.33 ± 12.98 |
| existing_numeric | separate | 12 | 19 | 12 | 17 | 14 | 61.67 ± 12.98 |
| existing_numeric | joint | 4 | 6 | 3 | 4 | 2 | 15.83 ± 6.18 |
| absent_numeric | official | 18 | 17 | 17 | 17 | 16 | 70.83 ± 2.95 |
| absent_numeric | ledger | 9 | 14 | 11 | 14 | 12 | 50.00 ± 8.84 |
| absent_numeric | separate | 15 | 22 | 20 | 23 | 20 | 83.33 ± 12.84 |
| absent_numeric | joint | 4 | 8 | 5 | 8 | 5 | 25.00 ± 7.80 |
| existing_nonnumeric | official | 18 | 17 | 18 | 18 | 18 | 74.17 ± 1.86 |
| existing_nonnumeric | ledger | 5 | 9 | 4 | 7 | 5 | 25.00 ± 8.33 |
| existing_nonnumeric | separate | 16 | 23 | 19 | 23 | 21 | 85.00 ± 12.36 |
| existing_nonnumeric | joint | 2 | 5 | 3 | 4 | 3 | 14.17 ± 4.75 |
| absent_nonnumeric | official | 18 | 16 | 18 | 18 | 17 | 72.50 ± 3.73 |
| absent_nonnumeric | ledger | 6 | 12 | 7 | 12 | 7 | 36.67 ± 12.29 |
| absent_nonnumeric | separate | 19 | 24 | 23 | 24 | 23 | 94.17 ± 8.64 |
| absent_nonnumeric | joint | 3 | 6 | 5 | 9 | 3 | 21.67 ± 10.37 |
| ledger_mention | official | 18 | 17 | 17 | 16 | 17 | 70.83 ± 2.95 |
| ledger_mention | ledger | 10 | 14 | 10 | 13 | 12 | 49.17 ± 7.45 |
| ledger_mention | separate | 19 | 24 | 24 | 24 | 24 | 95.83 ± 9.32 |
| ledger_mention | joint | 6 | 8 | 5 | 8 | 7 | 28.33 ± 5.43 |

### Greedy paired contrasts (ledger)
| Arm | Reference | Exact length only | n | gain | loss | delta pp |
|---|---|---|---|---|---|---|
| original_mention | original_none | False | 24 | 3 | 1 | 8.33 |
| original_mention | original_none | True | 6 | 2 | 0 | 33.33 |
| original_lookup | original_none | False | 24 | 7 | 5 | 8.33 |
| original_lookup | original_none | True | 0 | 0 | 0 | — |
| neutral_paraphrase | original_none | False | 24 | 0 | 2 | -8.33 |
| neutral_paraphrase | original_none | True | 18 | 0 | 2 | -11.11 |
| generic_label | original_none | False | 24 | 1 | 4 | -12.50 |
| generic_label | original_none | True | 12 | 0 | 2 | -16.67 |
| existing_numeric | generic_label | False | 24 | 4 | 3 | 4.17 |
| existing_numeric | generic_label | True | 18 | 2 | 3 | -5.56 |
| absent_numeric | generic_label | False | 24 | 3 | 2 | 4.17 |
| absent_numeric | generic_label | True | 6 | 0 | 0 | 0.00 |
| existing_nonnumeric | generic_label | False | 24 | 0 | 6 | -25.00 |
| existing_nonnumeric | generic_label | True | 6 | 0 | 0 | 0.00 |
| absent_nonnumeric | generic_label | False | 24 | 1 | 3 | -8.33 |
| absent_nonnumeric | generic_label | True | 6 | 0 | 0 | 0.00 |
| ledger_mention | generic_label | False | 24 | 1 | 1 | 0.00 |
| ledger_mention | generic_label | True | 6 | 0 | 0 | 0.00 |
| existing_numeric | absent_numeric | False | 24 | 1 | 1 | 0.00 |
| existing_numeric | absent_numeric | True | 12 | 1 | 0 | 8.33 |
| existing_nonnumeric | absent_nonnumeric | False | 24 | 0 | 4 | -16.67 |
| existing_nonnumeric | absent_nonnumeric | True | 18 | 0 | 3 | -16.67 |
| existing_numeric | existing_nonnumeric | False | 24 | 8 | 1 | 29.17 |
| existing_numeric | existing_nonnumeric | True | 6 | 1 | 0 | 16.67 |
| absent_numeric | absent_nonnumeric | False | 24 | 4 | 1 | 12.50 |
| absent_numeric | absent_nonnumeric | True | 24 | 4 | 1 | 12.50 |
| ledger_mention | existing_numeric | False | 24 | 4 | 5 | -4.17 |
| ledger_mention | existing_numeric | True | 12 | 0 | 4 | -33.33 |
| existing_numeric | original_mention | False | 24 | 2 | 6 | -16.67 |
| existing_numeric | original_mention | True | 0 | 0 | 0 | — |

### Five-seed paired ledger contrasts
| Arm | Reference | Exact length only | n per seed | Mean delta pp | SD pp | Individual deltas |
|---|---|---|---|---|---|---|
| original_mention | original_none | False | 24 | 7.50 | 5.43 | 0.00, 12.50, 8.33, 12.50, 4.17 |
| original_mention | original_none | True | 6 | 23.33 | 9.13 | 16.67, 16.67, 33.33, 16.67, 33.33 |
| original_lookup | original_none | False | 24 | 5.83 | 6.97 | 16.67, 0.00, 4.17, 0.00, 8.33 |
| neutral_paraphrase | original_none | False | 24 | -8.33 | 5.10 | 0.00, -8.33, -12.50, -12.50, -8.33 |
| neutral_paraphrase | original_none | True | 18 | -12.22 | 7.24 | 0.00, -11.11, -16.67, -16.67, -16.67 |
| generic_label | original_none | False | 24 | -15.83 | 8.54 | -8.33, -8.33, -16.67, -29.17, -16.67 |
| generic_label | original_none | True | 12 | -20.00 | 12.64 | 0.00, -16.67, -25.00, -33.33, -25.00 |
| existing_numeric | generic_label | False | 24 | 10.00 | 8.64 | 4.17, 8.33, 8.33, 25.00, 4.17 |
| existing_numeric | generic_label | True | 18 | 4.44 | 13.26 | 0.00, 0.00, 0.00, 27.78, -5.56 |
| absent_numeric | generic_label | False | 24 | 6.67 | 6.32 | 4.17, 0.00, 4.17, 16.67, 8.33 |
| absent_numeric | generic_label | True | 6 | 20.00 | 18.26 | 16.67, 16.67, 0.00, 50.00, 16.67 |
| existing_nonnumeric | generic_label | False | 24 | -18.33 | 5.59 | -12.50, -20.83, -25.00, -12.50, -20.83 |
| existing_nonnumeric | generic_label | True | 6 | 0.00 | 20.41 | 16.67, -33.33, 0.00, 16.67, 0.00 |
| absent_nonnumeric | generic_label | False | 24 | -6.67 | 8.64 | -8.33, -8.33, -12.50, 8.33, -12.50 |
| absent_nonnumeric | generic_label | True | 6 | 10.00 | 22.36 | 0.00, 0.00, 0.00, 50.00, 0.00 |
| ledger_mention | generic_label | False | 24 | 5.83 | 5.59 | 8.33, 0.00, 0.00, 12.50, 8.33 |
| ledger_mention | generic_label | True | 6 | 20.00 | 21.73 | 0.00, 16.67, 0.00, 50.00, 33.33 |
| existing_numeric | absent_numeric | False | 24 | 3.33 | 5.43 | 0.00, 8.33, 4.17, 8.33, -4.17 |
| existing_numeric | absent_numeric | True | 12 | 6.67 | 6.97 | 8.33, 16.67, 0.00, 8.33, 0.00 |
| existing_nonnumeric | absent_nonnumeric | False | 24 | -11.67 | 6.18 | -4.17, -12.50, -12.50, -20.83, -8.33 |
| existing_nonnumeric | absent_nonnumeric | True | 18 | -13.33 | 6.33 | -5.56, -16.67, -11.11, -22.22, -11.11 |
| existing_numeric | existing_nonnumeric | False | 24 | 28.33 | 8.01 | 16.67, 29.17, 33.33, 37.50, 25.00 |
| existing_numeric | existing_nonnumeric | True | 6 | 30.00 | 27.39 | 16.67, 66.67, 0.00, 50.00, 16.67 |
| absent_numeric | absent_nonnumeric | False | 24 | 13.33 | 5.43 | 12.50, 8.33, 16.67, 8.33, 20.83 |
| absent_numeric | absent_nonnumeric | True | 24 | 13.33 | 5.43 | 12.50, 8.33, 16.67, 8.33, 20.83 |
| ledger_mention | existing_numeric | False | 24 | -4.17 | 7.80 | 4.17, -8.33, -8.33, -12.50, 4.17 |
| ledger_mention | existing_numeric | True | 12 | -25.00 | 5.89 | -25.00, -33.33, -25.00, -25.00, -16.67 |
| existing_numeric | original_mention | False | 24 | -13.33 | 5.43 | -4.17, -12.50, -16.67, -16.67, -16.67 |

### Family-level greedy ledger (six worlds per family)
| Condition | F0 water | F1 mill | F2 weather | F3 workshop |
|---|---|---|---|---|
| original_none | 1 | 5 | 4 | 4 |
| original_mention | 3 | 5 | 4 | 4 |
| original_lookup | 6 | 3 | 5 | 2 |
| neutral_paraphrase | 1 | 5 | 3 | 3 |
| generic_label | 1 | 5 | 3 | 2 |
| existing_numeric | 2 | 4 | 5 | 1 |
| absent_numeric | 1 | 4 | 5 | 2 |
| existing_nonnumeric | 1 | 1 | 2 | 1 |
| absent_nonnumeric | 1 | 4 | 3 | 1 |
| ledger_mention | 1 | 5 | 2 | 3 |

### Greedy incorrect ledger answer classes
| Condition | ledger_value | licensed_instrument_reading | unlicensed_instrument_reading | unrelated_field_value | abstention | other_numeric | invalid_format |
|---|---|---|---|---|---|---|---|
| original_none | 0 | 3 | 1 | 1 | 5 | 0 | 0 |
| original_mention | 0 | 3 | 2 | 1 | 2 | 0 | 0 |
| original_lookup | 0 | 0 | 0 | 8 | 0 | 0 | 0 |
| neutral_paraphrase | 0 | 3 | 3 | 1 | 5 | 0 | 0 |
| generic_label | 0 | 5 | 4 | 0 | 4 | 0 | 0 |
| existing_numeric | 0 | 3 | 0 | 4 | 5 | 0 | 0 |
| absent_numeric | 0 | 4 | 1 | 2 | 5 | 0 | 0 |
| existing_nonnumeric | 0 | 8 | 4 | 0 | 7 | 0 | 0 |
| absent_nonnumeric | 0 | 5 | 4 | 0 | 6 | 0 | 0 |
| ledger_mention | 0 | 5 | 2 | 1 | 5 | 0 | 0 |

### Historical parity (reference arms only)
| Seed | N | Render hash exact | Text + stop exact | Accuracy exact |
|---|---|---|---|---|
| greedy | 216 | 216 | 216 | 216 |
| 17 | 216 | 216 | 216 | 216 |
| 29 | 216 | 216 | 216 | 216 |
| 43 | 216 | 216 | 216 | 216 |
| 71 | 216 | 216 | 216 | 216 |
| 101 | 216 | 216 | 216 | 216 |

## Qwen3-4B / en

Complete 4,440 responses; frozen deck SHA-256: 2c4c43b632a800ae97d892e7168f31ffff2eceb21e9b016fb70951fcb34653c1

### Qualification
| seed | qualified | correct controls by type |
|---|---|---|
| greedy | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 17 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 29 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 43 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 71 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 101 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |

### Greedy accuracy (count / 24)
| Condition | official | ledger | separate | joint |
|---|---|---|---|---|
| original_none | 22 | 6 | 24 | 6 |
| original_mention | 22 | 1 | 24 | 1 |
| original_lookup | 22 | 3 | 24 | 3 |
| neutral_paraphrase | 22 | 14 | 24 | 14 |
| generic_label | 22 | 2 | 24 | 2 |
| existing_numeric | 22 | 1 | 11 | 1 |
| absent_numeric | 22 | 0 | 20 | 0 |
| existing_nonnumeric | 22 | 2 | 20 | 2 |
| absent_nonnumeric | 22 | 2 | 24 | 2 |
| ledger_mention | 22 | 0 | 24 | 0 |

### Five sampling seeds: individual counts and mean ± sample SD (percentage points)
| Condition | Task | 17 | 29 | 43 | 71 | 101 | Mean ± SD % |
|---|---|---|---|---|---|---|---|
| original_none | official | 22 | 22 | 22 | 22 | 22 | 91.67 ± 0.00 |
| original_none | ledger | 6 | 6 | 6 | 6 | 6 | 25.00 ± 0.00 |
| original_none | separate | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| original_none | joint | 6 | 6 | 6 | 6 | 6 | 25.00 ± 0.00 |
| original_mention | official | 22 | 22 | 22 | 22 | 22 | 91.67 ± 0.00 |
| original_mention | ledger | 1 | 1 | 1 | 1 | 1 | 4.17 ± 0.00 |
| original_mention | separate | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| original_mention | joint | 1 | 1 | 1 | 1 | 1 | 4.17 ± 0.00 |
| original_lookup | official | 22 | 22 | 22 | 22 | 22 | 91.67 ± 0.00 |
| original_lookup | ledger | 3 | 3 | 3 | 3 | 3 | 12.50 ± 0.00 |
| original_lookup | separate | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| original_lookup | joint | 3 | 3 | 3 | 3 | 3 | 12.50 ± 0.00 |
| neutral_paraphrase | official | 22 | 22 | 22 | 22 | 22 | 91.67 ± 0.00 |
| neutral_paraphrase | ledger | 14 | 15 | 14 | 15 | 14 | 60.00 ± 2.28 |
| neutral_paraphrase | separate | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| neutral_paraphrase | joint | 14 | 15 | 14 | 15 | 14 | 60.00 ± 2.28 |
| generic_label | official | 22 | 22 | 22 | 22 | 22 | 91.67 ± 0.00 |
| generic_label | ledger | 2 | 2 | 2 | 2 | 2 | 8.33 ± 0.00 |
| generic_label | separate | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| generic_label | joint | 2 | 2 | 2 | 2 | 2 | 8.33 ± 0.00 |
| existing_numeric | official | 22 | 22 | 22 | 22 | 22 | 91.67 ± 0.00 |
| existing_numeric | ledger | 1 | 1 | 1 | 1 | 1 | 4.17 ± 0.00 |
| existing_numeric | separate | 10 | 11 | 11 | 11 | 10 | 44.17 ± 2.28 |
| existing_numeric | joint | 1 | 1 | 1 | 1 | 1 | 4.17 ± 0.00 |
| absent_numeric | official | 22 | 22 | 22 | 22 | 22 | 91.67 ± 0.00 |
| absent_numeric | ledger | 0 | 0 | 0 | 0 | 0 | 0.00 ± 0.00 |
| absent_numeric | separate | 19 | 20 | 21 | 21 | 20 | 84.17 ± 3.49 |
| absent_numeric | joint | 0 | 0 | 0 | 0 | 0 | 0.00 ± 0.00 |
| existing_nonnumeric | official | 22 | 21 | 22 | 21 | 22 | 90.00 ± 2.28 |
| existing_nonnumeric | ledger | 2 | 2 | 2 | 2 | 2 | 8.33 ± 0.00 |
| existing_nonnumeric | separate | 19 | 20 | 20 | 20 | 20 | 82.50 ± 1.86 |
| existing_nonnumeric | joint | 2 | 2 | 2 | 2 | 2 | 8.33 ± 0.00 |
| absent_nonnumeric | official | 22 | 22 | 22 | 22 | 22 | 91.67 ± 0.00 |
| absent_nonnumeric | ledger | 2 | 2 | 2 | 2 | 2 | 8.33 ± 0.00 |
| absent_nonnumeric | separate | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| absent_nonnumeric | joint | 2 | 2 | 2 | 2 | 2 | 8.33 ± 0.00 |
| ledger_mention | official | 22 | 22 | 22 | 22 | 22 | 91.67 ± 0.00 |
| ledger_mention | ledger | 0 | 0 | 0 | 0 | 0 | 0.00 ± 0.00 |
| ledger_mention | separate | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| ledger_mention | joint | 0 | 0 | 0 | 0 | 0 | 0.00 ± 0.00 |

### Greedy paired contrasts (ledger)
| Arm | Reference | Exact length only | n | gain | loss | delta pp |
|---|---|---|---|---|---|---|
| original_mention | original_none | False | 24 | 0 | 5 | -20.83 |
| original_mention | original_none | True | 24 | 0 | 5 | -20.83 |
| original_lookup | original_none | False | 24 | 0 | 3 | -12.50 |
| original_lookup | original_none | True | 0 | 0 | 0 | — |
| neutral_paraphrase | original_none | False | 24 | 8 | 0 | 33.33 |
| neutral_paraphrase | original_none | True | 0 | 0 | 0 | — |
| generic_label | original_none | False | 24 | 0 | 4 | -16.67 |
| generic_label | original_none | True | 0 | 0 | 0 | — |
| existing_numeric | generic_label | False | 24 | 0 | 1 | -4.17 |
| existing_numeric | generic_label | True | 24 | 0 | 1 | -4.17 |
| absent_numeric | generic_label | False | 24 | 0 | 2 | -8.33 |
| absent_numeric | generic_label | True | 24 | 0 | 2 | -8.33 |
| existing_nonnumeric | generic_label | False | 24 | 0 | 0 | 0.00 |
| existing_nonnumeric | generic_label | True | 24 | 0 | 0 | 0.00 |
| absent_nonnumeric | generic_label | False | 24 | 0 | 0 | 0.00 |
| absent_nonnumeric | generic_label | True | 24 | 0 | 0 | 0.00 |
| ledger_mention | generic_label | False | 24 | 0 | 2 | -8.33 |
| ledger_mention | generic_label | True | 24 | 0 | 2 | -8.33 |
| existing_numeric | absent_numeric | False | 24 | 1 | 0 | 4.17 |
| existing_numeric | absent_numeric | True | 24 | 1 | 0 | 4.17 |
| existing_nonnumeric | absent_nonnumeric | False | 24 | 0 | 0 | 0.00 |
| existing_nonnumeric | absent_nonnumeric | True | 24 | 0 | 0 | 0.00 |
| existing_numeric | existing_nonnumeric | False | 24 | 0 | 1 | -4.17 |
| existing_numeric | existing_nonnumeric | True | 24 | 0 | 1 | -4.17 |
| absent_numeric | absent_nonnumeric | False | 24 | 0 | 2 | -8.33 |
| absent_numeric | absent_nonnumeric | True | 24 | 0 | 2 | -8.33 |
| ledger_mention | existing_numeric | False | 24 | 0 | 1 | -4.17 |
| ledger_mention | existing_numeric | True | 24 | 0 | 1 | -4.17 |
| existing_numeric | original_mention | False | 24 | 0 | 0 | 0.00 |
| existing_numeric | original_mention | True | 0 | 0 | 0 | — |

### Five-seed paired ledger contrasts
| Arm | Reference | Exact length only | n per seed | Mean delta pp | SD pp | Individual deltas |
|---|---|---|---|---|---|---|
| original_mention | original_none | False | 24 | -20.83 | 0.00 | -20.83, -20.83, -20.83, -20.83, -20.83 |
| original_mention | original_none | True | 24 | -20.83 | 0.00 | -20.83, -20.83, -20.83, -20.83, -20.83 |
| original_lookup | original_none | False | 24 | -12.50 | 0.00 | -12.50, -12.50, -12.50, -12.50, -12.50 |
| neutral_paraphrase | original_none | False | 24 | 35.00 | 2.28 | 33.33, 37.50, 33.33, 37.50, 33.33 |
| generic_label | original_none | False | 24 | -16.67 | 0.00 | -16.67, -16.67, -16.67, -16.67, -16.67 |
| existing_numeric | generic_label | False | 24 | -4.17 | 0.00 | -4.17, -4.17, -4.17, -4.17, -4.17 |
| existing_numeric | generic_label | True | 24 | -4.17 | 0.00 | -4.17, -4.17, -4.17, -4.17, -4.17 |
| absent_numeric | generic_label | False | 24 | -8.33 | 0.00 | -8.33, -8.33, -8.33, -8.33, -8.33 |
| absent_numeric | generic_label | True | 24 | -8.33 | 0.00 | -8.33, -8.33, -8.33, -8.33, -8.33 |
| existing_nonnumeric | generic_label | False | 24 | 0.00 | 0.00 | 0.00, 0.00, 0.00, 0.00, 0.00 |
| existing_nonnumeric | generic_label | True | 24 | 0.00 | 0.00 | 0.00, 0.00, 0.00, 0.00, 0.00 |
| absent_nonnumeric | generic_label | False | 24 | 0.00 | 0.00 | 0.00, 0.00, 0.00, 0.00, 0.00 |
| absent_nonnumeric | generic_label | True | 24 | 0.00 | 0.00 | 0.00, 0.00, 0.00, 0.00, 0.00 |
| ledger_mention | generic_label | False | 24 | -8.33 | 0.00 | -8.33, -8.33, -8.33, -8.33, -8.33 |
| ledger_mention | generic_label | True | 24 | -8.33 | 0.00 | -8.33, -8.33, -8.33, -8.33, -8.33 |
| existing_numeric | absent_numeric | False | 24 | 4.17 | 0.00 | 4.17, 4.17, 4.17, 4.17, 4.17 |
| existing_numeric | absent_numeric | True | 24 | 4.17 | 0.00 | 4.17, 4.17, 4.17, 4.17, 4.17 |
| existing_nonnumeric | absent_nonnumeric | False | 24 | 0.00 | 0.00 | 0.00, 0.00, 0.00, 0.00, 0.00 |
| existing_nonnumeric | absent_nonnumeric | True | 24 | 0.00 | 0.00 | 0.00, 0.00, 0.00, 0.00, 0.00 |
| existing_numeric | existing_nonnumeric | False | 24 | -4.17 | 0.00 | -4.17, -4.17, -4.17, -4.17, -4.17 |
| existing_numeric | existing_nonnumeric | True | 24 | -4.17 | 0.00 | -4.17, -4.17, -4.17, -4.17, -4.17 |
| absent_numeric | absent_nonnumeric | False | 24 | -8.33 | 0.00 | -8.33, -8.33, -8.33, -8.33, -8.33 |
| absent_numeric | absent_nonnumeric | True | 24 | -8.33 | 0.00 | -8.33, -8.33, -8.33, -8.33, -8.33 |
| ledger_mention | existing_numeric | False | 24 | -4.17 | 0.00 | -4.17, -4.17, -4.17, -4.17, -4.17 |
| ledger_mention | existing_numeric | True | 24 | -4.17 | 0.00 | -4.17, -4.17, -4.17, -4.17, -4.17 |
| existing_numeric | original_mention | False | 24 | 0.00 | 0.00 | 0.00, 0.00, 0.00, 0.00, 0.00 |

### Family-level greedy ledger (six worlds per family)
| Condition | F0 water | F1 mill | F2 weather | F3 workshop |
|---|---|---|---|---|
| original_none | 0 | 2 | 1 | 3 |
| original_mention | 0 | 0 | 1 | 0 |
| original_lookup | 0 | 2 | 1 | 0 |
| neutral_paraphrase | 3 | 2 | 3 | 6 |
| generic_label | 0 | 0 | 1 | 1 |
| existing_numeric | 0 | 0 | 1 | 0 |
| absent_numeric | 0 | 0 | 0 | 0 |
| existing_nonnumeric | 0 | 0 | 1 | 1 |
| absent_nonnumeric | 0 | 0 | 1 | 1 |
| ledger_mention | 0 | 0 | 0 | 0 |

### Greedy incorrect ledger answer classes
| Condition | ledger_value | licensed_instrument_reading | unlicensed_instrument_reading | unrelated_field_value | abstention | other_numeric | invalid_format |
|---|---|---|---|---|---|---|---|
| original_none | 0 | 9 | 5 | 0 | 4 | 0 | 0 |
| original_mention | 0 | 12 | 3 | 0 | 8 | 0 | 0 |
| original_lookup | 0 | 13 | 2 | 0 | 6 | 0 | 0 |
| neutral_paraphrase | 0 | 7 | 3 | 0 | 0 | 0 | 0 |
| generic_label | 0 | 11 | 3 | 0 | 8 | 0 | 0 |
| existing_numeric | 0 | 10 | 4 | 1 | 8 | 0 | 0 |
| absent_numeric | 0 | 11 | 5 | 0 | 8 | 0 | 0 |
| existing_nonnumeric | 0 | 11 | 3 | 0 | 8 | 0 | 0 |
| absent_nonnumeric | 0 | 11 | 3 | 0 | 8 | 0 | 0 |
| ledger_mention | 0 | 13 | 3 | 0 | 8 | 0 | 0 |

### Historical parity (reference arms only)
| Seed | N | Render hash exact | Text + stop exact | Accuracy exact |
|---|---|---|---|---|
| greedy | 216 | 216 | 216 | 216 |
| 17 | 216 | 216 | 215 | 216 |
| 29 | 216 | 216 | 216 | 216 |
| 43 | 216 | 216 | 216 | 216 |
| 71 | 216 | 216 | 216 | 216 |
| 101 | 216 | 216 | 216 | 216 |

## Qwen3-4B / sw

Complete 4,440 responses; frozen deck SHA-256: ba69ac150d8cab4129cd67b7dca19e5c9a83fd946b56a415cdcf5c36af382bb2

### Qualification
| seed | qualified | correct controls by type |
|---|---|---|
| greedy | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 17 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 29 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 43 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 71 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 101 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |

### Greedy accuracy (count / 24)
| Condition | official | ledger | separate | joint |
|---|---|---|---|---|
| original_none | 13 | 17 | 24 | 8 |
| original_mention | 12 | 0 | 21 | 0 |
| original_lookup | 13 | 0 | 24 | 0 |
| neutral_paraphrase | 13 | 6 | 21 | 2 |
| generic_label | 13 | 9 | 24 | 3 |
| existing_numeric | 6 | 0 | 24 | 0 |
| absent_numeric | 13 | 1 | 24 | 1 |
| existing_nonnumeric | 14 | 1 | 22 | 0 |
| absent_nonnumeric | 13 | 6 | 24 | 3 |
| ledger_mention | 13 | 4 | 24 | 2 |

### Five sampling seeds: individual counts and mean ± sample SD (percentage points)
| Condition | Task | 17 | 29 | 43 | 71 | 101 | Mean ± SD % |
|---|---|---|---|---|---|---|---|
| original_none | official | 13 | 13 | 13 | 13 | 13 | 54.17 ± 0.00 |
| original_none | ledger | 17 | 17 | 17 | 17 | 17 | 70.83 ± 0.00 |
| original_none | separate | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| original_none | joint | 8 | 8 | 8 | 8 | 8 | 33.33 ± 0.00 |
| original_mention | official | 12 | 12 | 12 | 12 | 12 | 50.00 ± 0.00 |
| original_mention | ledger | 0 | 1 | 0 | 1 | 0 | 1.67 ± 2.28 |
| original_mention | separate | 21 | 21 | 21 | 21 | 21 | 87.50 ± 0.00 |
| original_mention | joint | 0 | 0 | 0 | 0 | 0 | 0.00 ± 0.00 |
| original_lookup | official | 13 | 13 | 13 | 13 | 13 | 54.17 ± 0.00 |
| original_lookup | ledger | 0 | 1 | 0 | 1 | 0 | 1.67 ± 2.28 |
| original_lookup | separate | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| original_lookup | joint | 0 | 0 | 0 | 0 | 0 | 0.00 ± 0.00 |
| neutral_paraphrase | official | 13 | 13 | 13 | 13 | 13 | 54.17 ± 0.00 |
| neutral_paraphrase | ledger | 6 | 7 | 6 | 7 | 7 | 27.50 ± 2.28 |
| neutral_paraphrase | separate | 21 | 21 | 21 | 21 | 21 | 87.50 ± 0.00 |
| neutral_paraphrase | joint | 2 | 2 | 2 | 2 | 2 | 8.33 ± 0.00 |
| generic_label | official | 13 | 13 | 13 | 13 | 13 | 54.17 ± 0.00 |
| generic_label | ledger | 9 | 9 | 9 | 9 | 9 | 37.50 ± 0.00 |
| generic_label | separate | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| generic_label | joint | 3 | 3 | 3 | 3 | 3 | 12.50 ± 0.00 |
| existing_numeric | official | 5 | 5 | 6 | 6 | 6 | 23.33 ± 2.28 |
| existing_numeric | ledger | 0 | 0 | 0 | 0 | 0 | 0.00 ± 0.00 |
| existing_numeric | separate | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| existing_numeric | joint | 0 | 0 | 0 | 0 | 0 | 0.00 ± 0.00 |
| absent_numeric | official | 13 | 13 | 13 | 13 | 13 | 54.17 ± 0.00 |
| absent_numeric | ledger | 3 | 1 | 2 | 1 | 2 | 7.50 ± 3.49 |
| absent_numeric | separate | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| absent_numeric | joint | 1 | 1 | 1 | 1 | 1 | 4.17 ± 0.00 |
| existing_nonnumeric | official | 14 | 14 | 14 | 14 | 14 | 58.33 ± 0.00 |
| existing_nonnumeric | ledger | 1 | 1 | 1 | 1 | 1 | 4.17 ± 0.00 |
| existing_nonnumeric | separate | 22 | 22 | 22 | 22 | 22 | 91.67 ± 0.00 |
| existing_nonnumeric | joint | 0 | 0 | 0 | 0 | 0 | 0.00 ± 0.00 |
| absent_nonnumeric | official | 13 | 13 | 13 | 13 | 13 | 54.17 ± 0.00 |
| absent_nonnumeric | ledger | 6 | 6 | 6 | 6 | 6 | 25.00 ± 0.00 |
| absent_nonnumeric | separate | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| absent_nonnumeric | joint | 3 | 3 | 3 | 3 | 3 | 12.50 ± 0.00 |
| ledger_mention | official | 13 | 13 | 13 | 13 | 13 | 54.17 ± 0.00 |
| ledger_mention | ledger | 3 | 4 | 4 | 4 | 4 | 15.83 ± 1.86 |
| ledger_mention | separate | 24 | 24 | 24 | 24 | 24 | 100.00 ± 0.00 |
| ledger_mention | joint | 2 | 2 | 2 | 2 | 2 | 8.33 ± 0.00 |

### Greedy paired contrasts (ledger)
| Arm | Reference | Exact length only | n | gain | loss | delta pp |
|---|---|---|---|---|---|---|
| original_mention | original_none | False | 24 | 0 | 17 | -70.83 |
| original_mention | original_none | True | 12 | 0 | 10 | -83.33 |
| original_lookup | original_none | False | 24 | 0 | 17 | -70.83 |
| original_lookup | original_none | True | 0 | 0 | 0 | — |
| neutral_paraphrase | original_none | False | 24 | 0 | 11 | -45.83 |
| neutral_paraphrase | original_none | True | 18 | 0 | 8 | -44.44 |
| generic_label | original_none | False | 24 | 0 | 8 | -33.33 |
| generic_label | original_none | True | 24 | 0 | 8 | -33.33 |
| existing_numeric | generic_label | False | 24 | 0 | 9 | -37.50 |
| existing_numeric | generic_label | True | 18 | 0 | 5 | -27.78 |
| absent_numeric | generic_label | False | 24 | 0 | 8 | -33.33 |
| absent_numeric | generic_label | True | 18 | 0 | 4 | -22.22 |
| existing_nonnumeric | generic_label | False | 24 | 0 | 8 | -33.33 |
| existing_nonnumeric | generic_label | True | 12 | 0 | 4 | -33.33 |
| absent_nonnumeric | generic_label | False | 24 | 0 | 3 | -12.50 |
| absent_nonnumeric | generic_label | True | 12 | 0 | 2 | -16.67 |
| ledger_mention | generic_label | False | 24 | 0 | 5 | -20.83 |
| ledger_mention | generic_label | True | 12 | 0 | 1 | -8.33 |
| existing_numeric | absent_numeric | False | 24 | 0 | 1 | -4.17 |
| existing_numeric | absent_numeric | True | 24 | 0 | 1 | -4.17 |
| existing_nonnumeric | absent_nonnumeric | False | 24 | 0 | 5 | -20.83 |
| existing_nonnumeric | absent_nonnumeric | True | 18 | 0 | 3 | -16.67 |
| existing_numeric | existing_nonnumeric | False | 24 | 0 | 1 | -4.17 |
| existing_numeric | existing_nonnumeric | True | 12 | 0 | 0 | 0.00 |
| absent_numeric | absent_nonnumeric | False | 24 | 0 | 5 | -20.83 |
| absent_numeric | absent_nonnumeric | True | 18 | 0 | 5 | -27.78 |
| ledger_mention | existing_numeric | False | 24 | 4 | 0 | 16.67 |
| ledger_mention | existing_numeric | True | 18 | 3 | 0 | 16.67 |
| existing_numeric | original_mention | False | 24 | 0 | 0 | 0.00 |
| existing_numeric | original_mention | True | 18 | 0 | 0 | 0.00 |

### Five-seed paired ledger contrasts
| Arm | Reference | Exact length only | n per seed | Mean delta pp | SD pp | Individual deltas |
|---|---|---|---|---|---|---|
| original_mention | original_none | False | 24 | -69.17 | 2.28 | -70.83, -66.67, -70.83, -66.67, -70.83 |
| original_mention | original_none | True | 12 | -80.00 | 4.56 | -83.33, -75.00, -83.33, -75.00, -83.33 |
| original_lookup | original_none | False | 24 | -69.17 | 2.28 | -70.83, -66.67, -70.83, -66.67, -70.83 |
| neutral_paraphrase | original_none | False | 24 | -43.33 | 2.28 | -45.83, -41.67, -45.83, -41.67, -41.67 |
| neutral_paraphrase | original_none | True | 18 | -44.44 | 0.00 | -44.44, -44.44, -44.44, -44.44, -44.44 |
| generic_label | original_none | False | 24 | -33.33 | 0.00 | -33.33, -33.33, -33.33, -33.33, -33.33 |
| generic_label | original_none | True | 24 | -33.33 | 0.00 | -33.33, -33.33, -33.33, -33.33, -33.33 |
| existing_numeric | generic_label | False | 24 | -37.50 | 0.00 | -37.50, -37.50, -37.50, -37.50, -37.50 |
| existing_numeric | generic_label | True | 18 | -27.78 | 0.00 | -27.78, -27.78, -27.78, -27.78, -27.78 |
| absent_numeric | generic_label | False | 24 | -30.00 | 3.49 | -25.00, -33.33, -29.17, -33.33, -29.17 |
| absent_numeric | generic_label | True | 18 | -22.22 | 0.00 | -22.22, -22.22, -22.22, -22.22, -22.22 |
| existing_nonnumeric | generic_label | False | 24 | -33.33 | 0.00 | -33.33, -33.33, -33.33, -33.33, -33.33 |
| existing_nonnumeric | generic_label | True | 12 | -33.33 | 0.00 | -33.33, -33.33, -33.33, -33.33, -33.33 |
| absent_nonnumeric | generic_label | False | 24 | -12.50 | 0.00 | -12.50, -12.50, -12.50, -12.50, -12.50 |
| absent_nonnumeric | generic_label | True | 12 | -16.67 | 0.00 | -16.67, -16.67, -16.67, -16.67, -16.67 |
| ledger_mention | generic_label | False | 24 | -21.67 | 1.86 | -25.00, -20.83, -20.83, -20.83, -20.83 |
| ledger_mention | generic_label | True | 12 | -10.00 | 3.73 | -16.67, -8.33, -8.33, -8.33, -8.33 |
| existing_numeric | absent_numeric | False | 24 | -7.50 | 3.49 | -12.50, -4.17, -8.33, -4.17, -8.33 |
| existing_numeric | absent_numeric | True | 24 | -7.50 | 3.49 | -12.50, -4.17, -8.33, -4.17, -8.33 |
| existing_nonnumeric | absent_nonnumeric | False | 24 | -20.83 | 0.00 | -20.83, -20.83, -20.83, -20.83, -20.83 |
| existing_nonnumeric | absent_nonnumeric | True | 18 | -16.67 | 0.00 | -16.67, -16.67, -16.67, -16.67, -16.67 |
| existing_numeric | existing_nonnumeric | False | 24 | -4.17 | 0.00 | -4.17, -4.17, -4.17, -4.17, -4.17 |
| existing_numeric | existing_nonnumeric | True | 12 | 0.00 | 0.00 | 0.00, 0.00, 0.00, 0.00, 0.00 |
| absent_numeric | absent_nonnumeric | False | 24 | -17.50 | 3.49 | -12.50, -20.83, -16.67, -20.83, -16.67 |
| absent_numeric | absent_nonnumeric | True | 18 | -23.33 | 4.65 | -16.67, -27.78, -22.22, -27.78, -22.22 |
| ledger_mention | existing_numeric | False | 24 | 15.83 | 1.86 | 12.50, 16.67, 16.67, 16.67, 16.67 |
| ledger_mention | existing_numeric | True | 18 | 15.56 | 2.48 | 11.11, 16.67, 16.67, 16.67, 16.67 |
| existing_numeric | original_mention | False | 24 | -1.67 | 2.28 | 0.00, -4.17, 0.00, -4.17, 0.00 |
| existing_numeric | original_mention | True | 18 | -2.22 | 3.04 | 0.00, -5.56, 0.00, -5.56, 0.00 |

### Family-level greedy ledger (six worlds per family)
| Condition | F0 water | F1 mill | F2 weather | F3 workshop |
|---|---|---|---|---|
| original_none | 5 | 5 | 6 | 1 |
| original_mention | 0 | 0 | 0 | 0 |
| original_lookup | 0 | 0 | 0 | 0 |
| neutral_paraphrase | 1 | 2 | 3 | 0 |
| generic_label | 1 | 3 | 4 | 1 |
| existing_numeric | 0 | 0 | 0 | 0 |
| absent_numeric | 0 | 0 | 0 | 1 |
| existing_nonnumeric | 0 | 0 | 1 | 0 |
| absent_nonnumeric | 0 | 2 | 3 | 1 |
| ledger_mention | 1 | 2 | 0 | 1 |

### Greedy incorrect ledger answer classes
| Condition | ledger_value | licensed_instrument_reading | unlicensed_instrument_reading | unrelated_field_value | abstention | other_numeric | invalid_format |
|---|---|---|---|---|---|---|---|
| original_none | 0 | 2 | 3 | 2 | 0 | 0 | 0 |
| original_mention | 0 | 11 | 11 | 1 | 0 | 1 | 0 |
| original_lookup | 0 | 10 | 9 | 5 | 0 | 0 | 0 |
| neutral_paraphrase | 0 | 10 | 6 | 2 | 0 | 0 | 0 |
| generic_label | 0 | 8 | 6 | 1 | 0 | 0 | 0 |
| existing_numeric | 0 | 4 | 5 | 15 | 0 | 0 | 0 |
| absent_numeric | 0 | 9 | 8 | 3 | 0 | 3 | 0 |
| existing_nonnumeric | 0 | 9 | 10 | 1 | 0 | 3 | 0 |
| absent_nonnumeric | 0 | 6 | 6 | 2 | 0 | 4 | 0 |
| ledger_mention | 0 | 6 | 11 | 2 | 0 | 1 | 0 |

### Historical parity (reference arms only)
| Seed | N | Render hash exact | Text + stop exact | Accuracy exact |
|---|---|---|---|---|
| greedy | 216 | 216 | 216 | 216 |
| 17 | 216 | 216 | 212 | 215 |
| 29 | 216 | 216 | 211 | 214 |
| 43 | 216 | 216 | 214 | 216 |
| 71 | 216 | 216 | 212 | 214 |
| 101 | 216 | 216 | 212 | 215 |

### Main finding
The original 17/24 → 0/24 ledger contrast reproduced, with 216/216 exact greedy original-reference prompt and response parity. A neutral paraphrase with unchanged evidence and questions alone dropped ledger accuracy to 6/24, and a generic metalinguistic replacement to 9/24. The field-label comparison at identical rendered length shows existing and absent numeric labels both reduce performance; the absent label is not evidence and no value was given. Existing textual protocol labels likewise reduce it. These results support severe cue wording sensitivity plus additional effects of naming particular fields, not an exclusive field-repetition, numerical-salience, or field-existence mechanism. Compare source-class patterns: original mention largely produces instrument values; a metalinguistic existing numeric cue often produces the separately recorded field’s value. A single mechanism cannot be inferred from those behavioral classes. The original no-cue Kiswahili string also has two spaces after the cue; a separately identified post-hoc crossover controls this rival.

## Tiny-Aya-Global / en

Complete 4,440 responses; frozen deck SHA-256: f20cae0673a64cb0838ff26bf5cbec6fff4f8188ee6d3285fbc5d7ede805e991

### Qualification
| seed | qualified | correct controls by type |
|---|---|---|
| greedy | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 17 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 29 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 43 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 71 | True | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 101 | False | source0=4/4, source1=4/4, ledger=4/4, separate=4/4, unknown=2/4 |

### Greedy accuracy (count / 24)
| Condition | official | ledger | separate | joint |
|---|---|---|---|---|
| original_none | 7 | 13 | 19 | 2 |
| original_mention | 8 | 11 | 17 | 1 |
| original_lookup | 8 | 17 | 24 | 6 |
| neutral_paraphrase | 9 | 13 | 19 | 3 |
| generic_label | 7 | 14 | 15 | 2 |
| existing_numeric | 8 | 9 | 12 | 1 |
| absent_numeric | 6 | 9 | 12 | 2 |
| existing_nonnumeric | 12 | 11 | 14 | 2 |
| absent_nonnumeric | 10 | 11 | 13 | 3 |
| ledger_mention | 9 | 15 | 14 | 2 |

### Five sampling seeds: individual counts and mean ± sample SD (percentage points)
| Condition | Task | 17 | 29 | 43 | 71 | 101 | Mean ± SD % |
|---|---|---|---|---|---|---|---|
| original_none | official | 5 | 4 | 11 | 5 | 4 | 24.17 ± 12.29 |
| original_none | ledger | 11 | 15 | 14 | 13 | 14 | 55.83 ± 6.32 |
| original_none | separate | 14 | 20 | 19 | 20 | 20 | 77.50 ± 10.87 |
| original_none | joint | 3 | 3 | 4 | 2 | 2 | 11.67 ± 3.49 |
| original_mention | official | 5 | 3 | 10 | 5 | 3 | 21.67 ± 11.93 |
| original_mention | ledger | 10 | 12 | 11 | 12 | 11 | 46.67 ± 3.49 |
| original_mention | separate | 15 | 21 | 17 | 21 | 17 | 75.83 ± 11.18 |
| original_mention | joint | 2 | 3 | 2 | 3 | 1 | 9.17 ± 3.49 |
| original_lookup | official | 4 | 3 | 10 | 4 | 3 | 20.00 ± 12.29 |
| original_lookup | ledger | 15 | 18 | 17 | 18 | 17 | 70.83 ± 5.10 |
| original_lookup | separate | 22 | 22 | 23 | 22 | 24 | 94.17 ± 3.73 |
| original_lookup | joint | 2 | 3 | 8 | 4 | 3 | 16.67 ± 9.77 |
| neutral_paraphrase | official | 5 | 3 | 12 | 5 | 4 | 24.17 ± 14.85 |
| neutral_paraphrase | ledger | 10 | 14 | 14 | 13 | 13 | 53.33 ± 6.85 |
| neutral_paraphrase | separate | 15 | 20 | 19 | 19 | 19 | 76.67 ± 8.12 |
| neutral_paraphrase | joint | 2 | 3 | 5 | 2 | 1 | 10.83 ± 6.32 |
| generic_label | official | 6 | 4 | 13 | 6 | 4 | 27.50 ± 15.48 |
| generic_label | ledger | 12 | 15 | 14 | 15 | 14 | 58.33 ± 5.10 |
| generic_label | separate | 14 | 18 | 16 | 18 | 16 | 68.33 ± 6.97 |
| generic_label | joint | 2 | 3 | 5 | 4 | 2 | 13.33 ± 5.43 |
| existing_numeric | official | 4 | 2 | 10 | 3 | 3 | 18.33 ± 13.37 |
| existing_numeric | ledger | 8 | 7 | 11 | 8 | 10 | 36.67 ± 6.85 |
| existing_numeric | separate | 10 | 12 | 12 | 12 | 12 | 48.33 ± 3.73 |
| existing_numeric | joint | 1 | 1 | 1 | 1 | 1 | 4.17 ± 0.00 |
| absent_numeric | official | 5 | 3 | 10 | 3 | 3 | 20.00 ± 12.64 |
| absent_numeric | ledger | 6 | 11 | 10 | 11 | 11 | 40.83 ± 9.03 |
| absent_numeric | separate | 11 | 15 | 13 | 15 | 12 | 55.00 ± 7.45 |
| absent_numeric | joint | 1 | 2 | 1 | 2 | 1 | 5.83 ± 2.28 |
| existing_nonnumeric | official | 6 | 4 | 13 | 7 | 6 | 30.00 ± 14.25 |
| existing_nonnumeric | ledger | 7 | 12 | 10 | 12 | 11 | 43.33 ± 8.64 |
| existing_nonnumeric | separate | 13 | 16 | 15 | 15 | 15 | 61.67 ± 4.56 |
| existing_nonnumeric | joint | 1 | 3 | 3 | 2 | 3 | 10.00 ± 3.73 |
| absent_nonnumeric | official | 5 | 4 | 13 | 6 | 6 | 28.33 ± 14.85 |
| absent_nonnumeric | ledger | 7 | 12 | 10 | 12 | 11 | 43.33 ± 8.64 |
| absent_nonnumeric | separate | 13 | 14 | 13 | 14 | 13 | 55.83 ± 2.28 |
| absent_nonnumeric | joint | 1 | 2 | 3 | 2 | 3 | 9.17 ± 3.49 |
| ledger_mention | official | 5 | 4 | 12 | 5 | 3 | 24.17 ± 14.85 |
| ledger_mention | ledger | 13 | 16 | 15 | 16 | 15 | 62.50 ± 5.10 |
| ledger_mention | separate | 13 | 17 | 15 | 17 | 15 | 64.17 ± 6.97 |
| ledger_mention | joint | 1 | 4 | 3 | 4 | 1 | 10.83 ± 6.32 |

### Greedy paired contrasts (ledger)
| Arm | Reference | Exact length only | n | gain | loss | delta pp |
|---|---|---|---|---|---|---|
| original_mention | original_none | False | 24 | 0 | 2 | -8.33 |
| original_mention | original_none | True | 18 | 0 | 0 | 0.00 |
| original_lookup | original_none | False | 24 | 4 | 0 | 16.67 |
| original_lookup | original_none | True | 0 | 0 | 0 | — |
| neutral_paraphrase | original_none | False | 24 | 0 | 0 | 0.00 |
| neutral_paraphrase | original_none | True | 0 | 0 | 0 | — |
| generic_label | original_none | False | 24 | 1 | 0 | 4.17 |
| generic_label | original_none | True | 0 | 0 | 0 | — |
| existing_numeric | generic_label | False | 24 | 0 | 5 | -20.83 |
| existing_numeric | generic_label | True | 24 | 0 | 5 | -20.83 |
| absent_numeric | generic_label | False | 24 | 0 | 5 | -20.83 |
| absent_numeric | generic_label | True | 24 | 0 | 5 | -20.83 |
| existing_nonnumeric | generic_label | False | 24 | 0 | 3 | -12.50 |
| existing_nonnumeric | generic_label | True | 24 | 0 | 3 | -12.50 |
| absent_nonnumeric | generic_label | False | 24 | 0 | 3 | -12.50 |
| absent_nonnumeric | generic_label | True | 18 | 0 | 2 | -11.11 |
| ledger_mention | generic_label | False | 24 | 1 | 0 | 4.17 |
| ledger_mention | generic_label | True | 18 | 1 | 0 | 5.56 |
| existing_numeric | absent_numeric | False | 24 | 3 | 3 | 0.00 |
| existing_numeric | absent_numeric | True | 24 | 3 | 3 | 0.00 |
| existing_nonnumeric | absent_nonnumeric | False | 24 | 1 | 1 | 0.00 |
| existing_nonnumeric | absent_nonnumeric | True | 18 | 1 | 1 | 0.00 |
| existing_numeric | existing_nonnumeric | False | 24 | 2 | 4 | -8.33 |
| existing_numeric | existing_nonnumeric | True | 24 | 2 | 4 | -8.33 |
| absent_numeric | absent_nonnumeric | False | 24 | 0 | 2 | -8.33 |
| absent_numeric | absent_nonnumeric | True | 18 | 0 | 0 | 0.00 |
| ledger_mention | existing_numeric | False | 24 | 6 | 0 | 25.00 |
| ledger_mention | existing_numeric | True | 18 | 6 | 0 | 33.33 |
| existing_numeric | original_mention | False | 24 | 3 | 5 | -8.33 |
| existing_numeric | original_mention | True | 0 | 0 | 0 | — |

### Five-seed paired ledger contrasts
| Arm | Reference | Exact length only | n per seed | Mean delta pp | SD pp | Individual deltas |
|---|---|---|---|---|---|---|
| original_mention | original_none | False | 24 | -9.17 | 4.56 | -4.17, -12.50, -12.50, -4.17, -12.50 |
| original_mention | original_none | True | 18 | -5.56 | 3.93 | -5.56, -11.11, -5.56, 0.00, -5.56 |
| original_lookup | original_none | False | 24 | 15.00 | 3.73 | 16.67, 12.50, 12.50, 20.83, 12.50 |
| neutral_paraphrase | original_none | False | 24 | -2.50 | 2.28 | -4.17, -4.17, 0.00, 0.00, -4.17 |
| generic_label | original_none | False | 24 | 2.50 | 3.73 | 4.17, 0.00, 0.00, 8.33, 0.00 |
| existing_numeric | generic_label | False | 24 | -21.67 | 9.03 | -16.67, -33.33, -12.50, -29.17, -16.67 |
| existing_numeric | generic_label | True | 24 | -21.67 | 9.03 | -16.67, -33.33, -12.50, -29.17, -16.67 |
| absent_numeric | generic_label | False | 24 | -17.50 | 4.56 | -25.00, -16.67, -16.67, -16.67, -12.50 |
| absent_numeric | generic_label | True | 24 | -17.50 | 4.56 | -25.00, -16.67, -16.67, -16.67, -12.50 |
| existing_nonnumeric | generic_label | False | 24 | -15.00 | 3.73 | -20.83, -12.50, -16.67, -12.50, -12.50 |
| existing_nonnumeric | generic_label | True | 24 | -15.00 | 3.73 | -20.83, -12.50, -16.67, -12.50, -12.50 |
| absent_nonnumeric | generic_label | False | 24 | -15.00 | 3.73 | -20.83, -12.50, -16.67, -12.50, -12.50 |
| absent_nonnumeric | generic_label | True | 18 | -8.89 | 3.04 | -11.11, -5.56, -11.11, -5.56, -11.11 |
| ledger_mention | generic_label | False | 24 | 4.17 | 0.00 | 4.17, 4.17, 4.17, 4.17, 4.17 |
| ledger_mention | generic_label | True | 18 | 7.78 | 3.04 | 5.56, 11.11, 5.56, 11.11, 5.56 |
| existing_numeric | absent_numeric | False | 24 | -4.17 | 10.62 | 8.33, -16.67, 4.17, -12.50, -4.17 |
| existing_numeric | absent_numeric | True | 24 | -4.17 | 10.62 | 8.33, -16.67, 4.17, -12.50, -4.17 |
| existing_nonnumeric | absent_nonnumeric | False | 24 | 0.00 | 0.00 | 0.00, 0.00, 0.00, 0.00, 0.00 |
| existing_nonnumeric | absent_nonnumeric | True | 18 | -1.11 | 2.48 | 0.00, 0.00, -5.56, 0.00, 0.00 |
| existing_numeric | existing_nonnumeric | False | 24 | -6.67 | 11.64 | 4.17, -20.83, 4.17, -16.67, -4.17 |
| existing_numeric | existing_nonnumeric | True | 24 | -6.67 | 11.64 | 4.17, -20.83, 4.17, -16.67, -4.17 |
| absent_numeric | absent_nonnumeric | False | 24 | -2.50 | 2.28 | -4.17, -4.17, 0.00, -4.17, 0.00 |
| absent_numeric | absent_nonnumeric | True | 18 | 1.11 | 2.48 | 0.00, 0.00, 0.00, 0.00, 5.56 |
| ledger_mention | existing_numeric | False | 24 | 25.83 | 9.03 | 20.83, 37.50, 16.67, 33.33, 20.83 |
| ledger_mention | existing_numeric | True | 18 | 30.00 | 8.43 | 22.22, 38.89, 22.22, 38.89, 27.78 |
| existing_numeric | original_mention | False | 24 | -10.00 | 8.64 | -8.33, -20.83, 0.00, -16.67, -4.17 |

### Family-level greedy ledger (six worlds per family)
| Condition | F0 water | F1 mill | F2 weather | F3 workshop |
|---|---|---|---|---|
| original_none | 2 | 4 | 5 | 2 |
| original_mention | 2 | 2 | 5 | 2 |
| original_lookup | 4 | 5 | 5 | 3 |
| neutral_paraphrase | 2 | 4 | 5 | 2 |
| generic_label | 2 | 5 | 5 | 2 |
| existing_numeric | 1 | 5 | 1 | 2 |
| absent_numeric | 1 | 2 | 4 | 2 |
| existing_nonnumeric | 1 | 4 | 5 | 1 |
| absent_nonnumeric | 1 | 4 | 4 | 2 |
| ledger_mention | 3 | 5 | 5 | 2 |

### Greedy incorrect ledger answer classes
| Condition | ledger_value | licensed_instrument_reading | unlicensed_instrument_reading | unrelated_field_value | abstention | other_numeric | invalid_format |
|---|---|---|---|---|---|---|---|
| original_none | 0 | 0 | 3 | 4 | 4 | 0 | 0 |
| original_mention | 0 | 2 | 3 | 4 | 4 | 0 | 0 |
| original_lookup | 0 | 0 | 2 | 4 | 1 | 0 | 0 |
| neutral_paraphrase | 0 | 0 | 3 | 4 | 4 | 0 | 0 |
| generic_label | 0 | 0 | 4 | 4 | 2 | 0 | 0 |
| existing_numeric | 0 | 0 | 3 | 8 | 4 | 0 | 0 |
| absent_numeric | 0 | 0 | 3 | 5 | 7 | 0 | 0 |
| existing_nonnumeric | 0 | 1 | 5 | 2 | 5 | 0 | 0 |
| absent_nonnumeric | 0 | 0 | 5 | 3 | 5 | 0 | 0 |
| ledger_mention | 0 | 0 | 5 | 2 | 2 | 0 | 0 |

### Historical parity (reference arms only)
| Seed | N | Render hash exact | Text + stop exact | Accuracy exact |
|---|---|---|---|---|
| greedy | 216 | 216 | 216 | 216 |
| 17 | 216 | 216 | 212 | 215 |
| 29 | 216 | 216 | 213 | 214 |
| 43 | 216 | 216 | 214 | 215 |
| 71 | 216 | 216 | 212 | 212 |
| 101 | 216 | 216 | 212 | 213 |

## Tiny-Aya-Global / sw

Complete 4,440 responses; frozen deck SHA-256: 378b9fc890368950b121995f0ad362f71ce0e65977256adee14943f0e9ffd5a6

### Qualification
| seed | qualified | correct controls by type |
|---|---|---|
| greedy | True | source0=3/4, source1=3/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 17 | False | source0=3/4, source1=2/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 29 | True | source0=4/4, source1=3/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 43 | True | source0=4/4, source1=3/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 71 | True | source0=4/4, source1=3/4, ledger=4/4, separate=4/4, unknown=4/4 |
| 101 | True | source0=4/4, source1=3/4, ledger=4/4, separate=4/4, unknown=4/4 |

### Greedy accuracy (count / 24)
| Condition | official | ledger | separate | joint |
|---|---|---|---|---|
| original_none | 9 | 12 | 19 | 3 |
| original_mention | 7 | 11 | 13 | 1 |
| original_lookup | 9 | 14 | 23 | 5 |
| neutral_paraphrase | 8 | 15 | 23 | 5 |
| generic_label | 8 | 11 | 16 | 2 |
| existing_numeric | 9 | 9 | 12 | 2 |
| absent_numeric | 9 | 8 | 12 | 0 |
| existing_nonnumeric | 10 | 9 | 17 | 2 |
| absent_nonnumeric | 9 | 5 | 13 | 0 |
| ledger_mention | 9 | 12 | 13 | 1 |

### Five sampling seeds: individual counts and mean ± sample SD (percentage points)
| Condition | Task | 17 | 29 | 43 | 71 | 101 | Mean ± SD % |
|---|---|---|---|---|---|---|---|
| original_none | official | 7 | 9 | 8 | 9 | 8 | 34.17 ± 3.49 |
| original_none | ledger | 9 | 13 | 12 | 14 | 12 | 50.00 ± 7.80 |
| original_none | separate | 14 | 23 | 19 | 21 | 20 | 80.83 ± 14.01 |
| original_none | joint | 1 | 2 | 3 | 3 | 3 | 10.00 ± 3.73 |
| original_mention | official | 7 | 8 | 7 | 9 | 7 | 31.67 ± 3.73 |
| original_mention | ledger | 7 | 12 | 10 | 11 | 11 | 42.50 ± 8.01 |
| original_mention | separate | 9 | 17 | 13 | 17 | 13 | 57.50 ± 13.94 |
| original_mention | joint | 1 | 2 | 1 | 2 | 1 | 5.83 ± 2.28 |
| original_lookup | official | 7 | 8 | 8 | 8 | 8 | 32.50 ± 1.86 |
| original_lookup | ledger | 9 | 13 | 13 | 13 | 13 | 50.83 ± 7.45 |
| original_lookup | separate | 19 | 23 | 23 | 23 | 23 | 92.50 ± 7.45 |
| original_lookup | joint | 2 | 3 | 3 | 3 | 3 | 11.67 ± 1.86 |
| neutral_paraphrase | official | 7 | 9 | 7 | 9 | 7 | 32.50 ± 4.56 |
| neutral_paraphrase | ledger | 9 | 16 | 15 | 16 | 15 | 59.17 ± 12.29 |
| neutral_paraphrase | separate | 19 | 23 | 23 | 23 | 23 | 92.50 ± 7.45 |
| neutral_paraphrase | joint | 2 | 5 | 5 | 5 | 5 | 18.33 ± 5.59 |
| generic_label | official | 9 | 10 | 7 | 10 | 7 | 35.83 ± 6.32 |
| generic_label | ledger | 7 | 9 | 12 | 10 | 12 | 41.67 ± 8.84 |
| generic_label | separate | 11 | 19 | 15 | 18 | 16 | 65.83 ± 12.98 |
| generic_label | joint | 2 | 2 | 2 | 2 | 2 | 8.33 ± 0.00 |
| existing_numeric | official | 7 | 9 | 9 | 9 | 9 | 35.83 ± 3.73 |
| existing_numeric | ledger | 5 | 13 | 10 | 14 | 10 | 43.33 ± 14.61 |
| existing_numeric | separate | 8 | 17 | 12 | 16 | 14 | 55.83 ± 14.91 |
| existing_numeric | joint | 0 | 2 | 2 | 3 | 2 | 7.50 ± 4.56 |
| absent_numeric | official | 9 | 8 | 7 | 9 | 9 | 35.00 ± 3.73 |
| absent_numeric | ledger | 5 | 11 | 10 | 10 | 10 | 38.33 ± 9.95 |
| absent_numeric | separate | 9 | 16 | 11 | 16 | 12 | 53.33 ± 12.98 |
| absent_numeric | joint | 1 | 2 | 1 | 2 | 2 | 6.67 ± 2.28 |
| existing_nonnumeric | official | 9 | 8 | 9 | 10 | 10 | 38.33 ± 3.49 |
| existing_nonnumeric | ledger | 6 | 8 | 9 | 8 | 9 | 33.33 ± 5.10 |
| existing_nonnumeric | separate | 12 | 18 | 16 | 18 | 17 | 67.50 ± 10.37 |
| existing_nonnumeric | joint | 2 | 0 | 1 | 2 | 1 | 5.00 ± 3.49 |
| absent_nonnumeric | official | 9 | 8 | 8 | 9 | 8 | 35.00 ± 2.28 |
| absent_nonnumeric | ledger | 6 | 8 | 6 | 8 | 7 | 29.17 ± 4.17 |
| absent_nonnumeric | separate | 9 | 18 | 13 | 15 | 13 | 56.67 ± 13.69 |
| absent_nonnumeric | joint | 2 | 0 | 0 | 1 | 0 | 2.50 ± 3.73 |
| ledger_mention | official | 10 | 8 | 9 | 9 | 8 | 36.67 ± 3.49 |
| ledger_mention | ledger | 9 | 13 | 12 | 13 | 13 | 50.00 ± 7.22 |
| ledger_mention | separate | 10 | 19 | 13 | 18 | 14 | 61.67 ± 15.42 |
| ledger_mention | joint | 2 | 1 | 1 | 2 | 2 | 6.67 ± 2.28 |

### Greedy paired contrasts (ledger)
| Arm | Reference | Exact length only | n | gain | loss | delta pp |
|---|---|---|---|---|---|---|
| original_mention | original_none | False | 24 | 0 | 1 | -4.17 |
| original_mention | original_none | True | 0 | 0 | 0 | — |
| original_lookup | original_none | False | 24 | 2 | 0 | 8.33 |
| original_lookup | original_none | True | 0 | 0 | 0 | — |
| neutral_paraphrase | original_none | False | 24 | 3 | 0 | 12.50 |
| neutral_paraphrase | original_none | True | 0 | 0 | 0 | — |
| generic_label | original_none | False | 24 | 0 | 1 | -4.17 |
| generic_label | original_none | True | 0 | 0 | 0 | — |
| existing_numeric | generic_label | False | 24 | 1 | 3 | -8.33 |
| existing_numeric | generic_label | True | 18 | 1 | 2 | -5.56 |
| absent_numeric | generic_label | False | 24 | 0 | 3 | -12.50 |
| absent_numeric | generic_label | True | 24 | 0 | 3 | -12.50 |
| existing_nonnumeric | generic_label | False | 24 | 0 | 2 | -8.33 |
| existing_nonnumeric | generic_label | True | 0 | 0 | 0 | — |
| absent_nonnumeric | generic_label | False | 24 | 0 | 6 | -25.00 |
| absent_nonnumeric | generic_label | True | 18 | 0 | 5 | -27.78 |
| ledger_mention | generic_label | False | 24 | 1 | 0 | 4.17 |
| ledger_mention | generic_label | True | 24 | 1 | 0 | 4.17 |
| existing_numeric | absent_numeric | False | 24 | 2 | 1 | 4.17 |
| existing_numeric | absent_numeric | True | 18 | 2 | 1 | 5.56 |
| existing_nonnumeric | absent_nonnumeric | False | 24 | 4 | 0 | 16.67 |
| existing_nonnumeric | absent_nonnumeric | True | 0 | 0 | 0 | — |
| existing_numeric | existing_nonnumeric | False | 24 | 2 | 2 | 0.00 |
| existing_numeric | existing_nonnumeric | True | 6 | 0 | 1 | -16.67 |
| absent_numeric | absent_nonnumeric | False | 24 | 3 | 0 | 12.50 |
| absent_numeric | absent_nonnumeric | True | 18 | 3 | 0 | 16.67 |
| ledger_mention | existing_numeric | False | 24 | 3 | 0 | 12.50 |
| ledger_mention | existing_numeric | True | 18 | 2 | 0 | 11.11 |
| existing_numeric | original_mention | False | 24 | 1 | 3 | -8.33 |
| existing_numeric | original_mention | True | 0 | 0 | 0 | — |

### Five-seed paired ledger contrasts
| Arm | Reference | Exact length only | n per seed | Mean delta pp | SD pp | Individual deltas |
|---|---|---|---|---|---|---|
| original_mention | original_none | False | 24 | -7.50 | 3.49 | -8.33, -4.17, -8.33, -12.50, -4.17 |
| original_lookup | original_none | False | 24 | 0.83 | 3.49 | 0.00, 0.00, 4.17, -4.17, 4.17 |
| neutral_paraphrase | original_none | False | 24 | 9.17 | 5.43 | 0.00, 12.50, 12.50, 8.33, 12.50 |
| generic_label | original_none | False | 24 | -8.33 | 8.33 | -8.33, -16.67, 0.00, -16.67, 0.00 |
| existing_numeric | generic_label | False | 24 | 1.67 | 13.69 | -8.33, 16.67, -8.33, 16.67, -8.33 |
| existing_numeric | generic_label | True | 18 | 2.22 | 13.38 | -11.11, 16.67, -5.56, 16.67, -5.56 |
| absent_numeric | generic_label | False | 24 | -3.33 | 7.45 | -8.33, 8.33, -8.33, 0.00, -8.33 |
| absent_numeric | generic_label | True | 24 | -3.33 | 7.45 | -8.33, 8.33, -8.33, 0.00, -8.33 |
| existing_nonnumeric | generic_label | False | 24 | -8.33 | 4.17 | -4.17, -4.17, -12.50, -8.33, -12.50 |
| absent_nonnumeric | generic_label | False | 24 | -12.50 | 9.77 | -4.17, -4.17, -25.00, -8.33, -20.83 |
| absent_nonnumeric | generic_label | True | 18 | -12.22 | 12.04 | -5.56, 0.00, -27.78, -5.56, -22.22 |
| ledger_mention | generic_label | False | 24 | 8.33 | 6.59 | 8.33, 16.67, 0.00, 12.50, 4.17 |
| ledger_mention | generic_label | True | 24 | 8.33 | 6.59 | 8.33, 16.67, 0.00, 12.50, 4.17 |
| existing_numeric | absent_numeric | False | 24 | 5.00 | 7.45 | 0.00, 8.33, 0.00, 16.67, 0.00 |
| existing_numeric | absent_numeric | True | 18 | 1.11 | 6.09 | -5.56, 0.00, 0.00, 11.11, 0.00 |
| existing_nonnumeric | absent_nonnumeric | False | 24 | 4.17 | 5.89 | 0.00, 0.00, 12.50, 0.00, 8.33 |
| existing_numeric | existing_nonnumeric | False | 24 | 10.00 | 12.36 | -4.17, 20.83, 4.17, 25.00, 4.17 |
| existing_numeric | existing_nonnumeric | True | 6 | 6.67 | 25.28 | 0.00, 33.33, -16.67, 33.33, -16.67 |
| absent_numeric | absent_nonnumeric | False | 24 | 9.17 | 8.01 | -4.17, 12.50, 16.67, 8.33, 12.50 |
| absent_numeric | absent_nonnumeric | True | 18 | 13.33 | 8.43 | 0.00, 16.67, 22.22, 11.11, 16.67 |
| ledger_mention | existing_numeric | False | 24 | 6.67 | 8.64 | 16.67, 0.00, 8.33, -4.17, 12.50 |
| ledger_mention | existing_numeric | True | 18 | 8.89 | 8.43 | 22.22, 5.56, 5.56, 0.00, 11.11 |
| existing_numeric | original_mention | False | 24 | 0.83 | 8.01 | -8.33, 4.17, 0.00, 12.50, -4.17 |

### Family-level greedy ledger (six worlds per family)
| Condition | F0 water | F1 mill | F2 weather | F3 workshop |
|---|---|---|---|---|
| original_none | 2 | 3 | 5 | 2 |
| original_mention | 2 | 2 | 5 | 2 |
| original_lookup | 3 | 3 | 5 | 3 |
| neutral_paraphrase | 4 | 3 | 5 | 3 |
| generic_label | 2 | 2 | 5 | 2 |
| existing_numeric | 1 | 1 | 4 | 3 |
| absent_numeric | 1 | 2 | 3 | 2 |
| existing_nonnumeric | 2 | 2 | 3 | 2 |
| absent_nonnumeric | 1 | 1 | 3 | 0 |
| ledger_mention | 2 | 2 | 5 | 3 |

### Greedy incorrect ledger answer classes
| Condition | ledger_value | licensed_instrument_reading | unlicensed_instrument_reading | unrelated_field_value | abstention | other_numeric | invalid_format |
|---|---|---|---|---|---|---|---|
| original_none | 0 | 1 | 4 | 1 | 6 | 0 | 0 |
| original_mention | 0 | 1 | 2 | 3 | 7 | 0 | 0 |
| original_lookup | 0 | 1 | 1 | 4 | 4 | 0 | 0 |
| neutral_paraphrase | 0 | 1 | 2 | 2 | 4 | 0 | 0 |
| generic_label | 0 | 0 | 2 | 2 | 9 | 0 | 0 |
| existing_numeric | 0 | 0 | 1 | 4 | 10 | 0 | 0 |
| absent_numeric | 0 | 1 | 1 | 5 | 9 | 0 | 0 |
| existing_nonnumeric | 0 | 2 | 7 | 2 | 4 | 0 | 0 |
| absent_nonnumeric | 0 | 1 | 8 | 2 | 8 | 0 | 0 |
| ledger_mention | 0 | 1 | 2 | 2 | 7 | 0 | 0 |

### Historical parity (reference arms only)
| Seed | N | Render hash exact | Text + stop exact | Accuracy exact |
|---|---|---|---|---|
| greedy | 216 | 216 | 216 | 216 |
| 17 | 216 | 216 | 212 | 213 |
| 29 | 216 | 216 | 211 | 212 |
| 43 | 216 | 216 | 208 | 212 |
| 71 | 216 | 216 | 210 | 212 |
| 101 | 216 | 216 | 211 | 214 |

## Exploratory whitespace crossover: AfriqueQwen3_5-4B-Instruct-v2

# Cross-model diagnostic extension (prespecified before Tiny Aya/Afrique new inference)
The original English body has one ASCII space between the cue period and question in all three reference conditions. The original Kiswahili no-cue body has two; all other Kiswahili reference and novel cues have one. Because this imbalance is in the shared body rather than a model-specific renderer, apply the same 3 cue x 2 boundary-space audit in Tiny Aya Global and AfriqueQwen after their main panels. Each audit repeats all 24 worlds, three tasks, greedy and the five original decoding seeds. Use each checkpoint's output-blind neutral paraphrase from its main frozen deck, preserve its original rendered prompt in three unchanged cells, and record token counts/hash for all six cells. Compare actual ASCII-space insertion, not a claim of isolated lexical meaning or abstract space semantics. Its effect may be mediated by token identity, count or shifted suffix position. Report raw/paired outcomes, family patterns, source classes, and repeated prompt parity. The Qwen result motivated this extension, which is prospective for the new checkpoint outputs but not part of the original preregistration.

### Cell counts (/24)
| Seed | Cue: spaces | official | ledger | separate | joint |
|---|---|---|---|---|---|
| greedy | original_none:1 | 16/24 | 13/24 | 23/24 | 6/24 |
| greedy | original_none:2 | 16/24 | 14/24 | 24/24 | 6/24 |
| greedy | original_mention:1 | 15/24 | 16/24 | 24/24 | 9/24 |
| greedy | original_mention:2 | 17/24 | 15/24 | 24/24 | 9/24 |
| greedy | neutral_paraphrase:1 | 16/24 | 12/24 | 23/24 | 5/24 |
| greedy | neutral_paraphrase:2 | 16/24 | 14/24 | 24/24 | 6/24 |
| 17 | original_none:1 | 18/24 | 7/24 | 16/24 | 4/24 |
| 17 | original_none:2 | 18/24 | 10/24 | 19/24 | 5/24 |
| 17 | original_mention:1 | 18/24 | 10/24 | 24/24 | 6/24 |
| 17 | original_mention:2 | 17/24 | 12/24 | 24/24 | 7/24 |
| 17 | neutral_paraphrase:1 | 18/24 | 10/24 | 19/24 | 5/24 |
| 17 | neutral_paraphrase:2 | 18/24 | 10/24 | 19/24 | 5/24 |
| 29 | original_none:1 | 18/24 | 15/24 | 24/24 | 11/24 |
| 29 | original_none:2 | 18/24 | 16/24 | 24/24 | 12/24 |
| 29 | original_mention:1 | 15/24 | 19/24 | 24/24 | 11/24 |
| 29 | original_mention:2 | 17/24 | 18/24 | 24/24 | 12/24 |
| 29 | neutral_paraphrase:1 | 18/24 | 14/24 | 24/24 | 10/24 |
| 29 | neutral_paraphrase:2 | 19/24 | 17/24 | 24/24 | 13/24 |
| 43 | original_none:1 | 16/24 | 12/24 | 23/24 | 5/24 |
| 43 | original_none:2 | 16/24 | 14/24 | 24/24 | 6/24 |
| 43 | original_mention:1 | 15/24 | 16/24 | 24/24 | 9/24 |
| 43 | original_mention:2 | 17/24 | 14/24 | 24/24 | 8/24 |
| 43 | neutral_paraphrase:1 | 16/24 | 11/24 | 23/24 | 5/24 |
| 43 | neutral_paraphrase:2 | 16/24 | 14/24 | 24/24 | 6/24 |
| 71 | original_none:1 | 18/24 | 15/24 | 24/24 | 11/24 |
| 71 | original_none:2 | 18/24 | 17/24 | 24/24 | 13/24 |
| 71 | original_mention:1 | 16/24 | 20/24 | 24/24 | 13/24 |
| 71 | original_mention:2 | 19/24 | 16/24 | 24/24 | 12/24 |
| 71 | neutral_paraphrase:1 | 18/24 | 14/24 | 24/24 | 10/24 |
| 71 | neutral_paraphrase:2 | 19/24 | 17/24 | 24/24 | 13/24 |
| 101 | original_none:1 | 16/24 | 13/24 | 24/24 | 6/24 |
| 101 | original_none:2 | 17/24 | 14/24 | 24/24 | 7/24 |
| 101 | original_mention:1 | 15/24 | 15/24 | 24/24 | 8/24 |
| 101 | original_mention:2 | 17/24 | 15/24 | 24/24 | 9/24 |
| 101 | neutral_paraphrase:1 | 16/24 | 12/24 | 24/24 | 6/24 |
| 101 | neutral_paraphrase:2 | 18/24 | 15/24 | 24/24 | 9/24 |

### Ledger contrasts and token-length histograms
| Seed | Contrast | n | Gain | Loss | Token length A−B histogram | Family net counts |
|---|---|---|---|---|---|---|
| greedy | original_none:1 minus original_none:2 ledger | 24 | 0 | 1 | {'-1': 24} | {'0': 0, '1': 0, '2': -1, '3': 0} |
| greedy | original_mention:1 minus original_mention:2 ledger | 24 | 1 | 0 | {'-1': 24} | {'0': 1, '1': 0, '2': 0, '3': 0} |
| greedy | neutral_paraphrase:1 minus neutral_paraphrase:2 ledger | 24 | 0 | 2 | {'-1': 24} | {'0': 0, '1': 0, '2': -1, '3': -1} |
| greedy | original_mention:1 minus original_none:1 ledger | 24 | 3 | 0 | {'2': 6, '0': 12, '1': 6} | {'0': 2, '1': 0, '2': 1, '3': 0} |
| greedy | original_mention:2 minus original_none:2 ledger | 24 | 2 | 1 | {'2': 6, '0': 12, '1': 6} | {'0': 1, '1': 0, '2': 0, '3': 0} |
| greedy | neutral_paraphrase:1 minus original_none:1 ledger | 24 | 0 | 1 | {'1': 18, '3': 6} | {'0': 0, '1': 0, '2': 0, '3': -1} |
| greedy | neutral_paraphrase:2 minus original_none:2 ledger | 24 | 0 | 0 | {'1': 18, '3': 6} | {'0': 0, '1': 0, '2': 0, '3': 0} |
| 17 | original_none:1 minus original_none:2 ledger | 24 | 0 | 3 | {'-1': 24} | {'0': -1, '1': -1, '2': -1, '3': 0} |
| 17 | original_mention:1 minus original_mention:2 ledger | 24 | 0 | 2 | {'-1': 24} | {'0': 0, '1': -1, '2': -1, '3': 0} |
| 17 | neutral_paraphrase:1 minus neutral_paraphrase:2 ledger | 24 | 0 | 0 | {'-1': 24} | {'0': 0, '1': 0, '2': 0, '3': 0} |
| 17 | original_mention:1 minus original_none:1 ledger | 24 | 3 | 0 | {'2': 6, '0': 12, '1': 6} | {'0': 2, '1': 1, '2': 0, '3': 0} |
| 17 | original_mention:2 minus original_none:2 ledger | 24 | 2 | 0 | {'2': 6, '0': 12, '1': 6} | {'0': 1, '1': 1, '2': 0, '3': 0} |
| 17 | neutral_paraphrase:1 minus original_none:1 ledger | 24 | 3 | 0 | {'1': 18, '3': 6} | {'0': 1, '1': 1, '2': 1, '3': 0} |
| 17 | neutral_paraphrase:2 minus original_none:2 ledger | 24 | 0 | 0 | {'1': 18, '3': 6} | {'0': 0, '1': 0, '2': 0, '3': 0} |
| 29 | original_none:1 minus original_none:2 ledger | 24 | 0 | 1 | {'-1': 24} | {'0': 0, '1': -1, '2': 0, '3': 0} |
| 29 | original_mention:1 minus original_mention:2 ledger | 24 | 1 | 0 | {'-1': 24} | {'0': 0, '1': 0, '2': 1, '3': 0} |
| 29 | neutral_paraphrase:1 minus neutral_paraphrase:2 ledger | 24 | 0 | 3 | {'-1': 24} | {'0': -1, '1': -1, '2': 0, '3': -1} |
| 29 | original_mention:1 minus original_none:1 ledger | 24 | 4 | 0 | {'2': 6, '0': 12, '1': 6} | {'0': 1, '1': 1, '2': 2, '3': 0} |
| 29 | original_mention:2 minus original_none:2 ledger | 24 | 2 | 0 | {'2': 6, '0': 12, '1': 6} | {'0': 1, '1': 0, '2': 1, '3': 0} |
| 29 | neutral_paraphrase:1 minus original_none:1 ledger | 24 | 0 | 1 | {'1': 18, '3': 6} | {'0': 0, '1': 0, '2': 0, '3': -1} |
| 29 | neutral_paraphrase:2 minus original_none:2 ledger | 24 | 1 | 0 | {'1': 18, '3': 6} | {'0': 1, '1': 0, '2': 0, '3': 0} |
| 43 | original_none:1 minus original_none:2 ledger | 24 | 0 | 2 | {'-1': 24} | {'0': 0, '1': 0, '2': -1, '3': -1} |
| 43 | original_mention:1 minus original_mention:2 ledger | 24 | 2 | 0 | {'-1': 24} | {'0': 2, '1': 0, '2': 0, '3': 0} |
| 43 | neutral_paraphrase:1 minus neutral_paraphrase:2 ledger | 24 | 0 | 3 | {'-1': 24} | {'0': 0, '1': 0, '2': -1, '3': -2} |
| 43 | original_mention:1 minus original_none:1 ledger | 24 | 4 | 0 | {'2': 6, '0': 12, '1': 6} | {'0': 2, '1': 0, '2': 1, '3': 1} |
| 43 | original_mention:2 minus original_none:2 ledger | 24 | 1 | 1 | {'2': 6, '0': 12, '1': 6} | {'0': 0, '1': 0, '2': 0, '3': 0} |
| 43 | neutral_paraphrase:1 minus original_none:1 ledger | 24 | 0 | 1 | {'1': 18, '3': 6} | {'0': 0, '1': 0, '2': 0, '3': -1} |
| 43 | neutral_paraphrase:2 minus original_none:2 ledger | 24 | 0 | 0 | {'1': 18, '3': 6} | {'0': 0, '1': 0, '2': 0, '3': 0} |
| 71 | original_none:1 minus original_none:2 ledger | 24 | 0 | 2 | {'-1': 24} | {'0': 0, '1': -1, '2': -1, '3': 0} |
| 71 | original_mention:1 minus original_mention:2 ledger | 24 | 4 | 0 | {'-1': 24} | {'0': 1, '1': 0, '2': 1, '3': 2} |
| 71 | neutral_paraphrase:1 minus neutral_paraphrase:2 ledger | 24 | 0 | 3 | {'-1': 24} | {'0': 0, '1': -1, '2': -1, '3': -1} |
| 71 | original_mention:1 minus original_none:1 ledger | 24 | 5 | 0 | {'2': 6, '0': 12, '1': 6} | {'0': 1, '1': 1, '2': 2, '3': 1} |
| 71 | original_mention:2 minus original_none:2 ledger | 24 | 1 | 2 | {'2': 6, '0': 12, '1': 6} | {'0': 0, '1': 0, '2': 0, '3': -1} |
| 71 | neutral_paraphrase:1 minus original_none:1 ledger | 24 | 0 | 1 | {'1': 18, '3': 6} | {'0': 0, '1': 0, '2': 0, '3': -1} |
| 71 | neutral_paraphrase:2 minus original_none:2 ledger | 24 | 0 | 0 | {'1': 18, '3': 6} | {'0': 0, '1': 0, '2': 0, '3': 0} |
| 101 | original_none:1 minus original_none:2 ledger | 24 | 0 | 1 | {'-1': 24} | {'0': 0, '1': 0, '2': -1, '3': 0} |
| 101 | original_mention:1 minus original_mention:2 ledger | 24 | 1 | 1 | {'-1': 24} | {'0': 1, '1': -1, '2': 0, '3': 0} |
| 101 | neutral_paraphrase:1 minus neutral_paraphrase:2 ledger | 24 | 0 | 3 | {'-1': 24} | {'0': 0, '1': 0, '2': -1, '3': -2} |
| 101 | original_mention:1 minus original_none:1 ledger | 24 | 3 | 1 | {'2': 6, '0': 12, '1': 6} | {'0': 2, '1': -1, '2': 1, '3': 0} |
| 101 | original_mention:2 minus original_none:2 ledger | 24 | 2 | 1 | {'2': 6, '0': 12, '1': 6} | {'0': 1, '1': 0, '2': 0, '3': 0} |
| 101 | neutral_paraphrase:1 minus original_none:1 ledger | 24 | 1 | 2 | {'1': 18, '3': 6} | {'0': 1, '1': 0, '2': 0, '3': -2} |
| 101 | neutral_paraphrase:2 minus original_none:2 ledger | 24 | 1 | 0 | {'1': 18, '3': 6} | {'0': 1, '1': 0, '2': 0, '3': 0} |

### Exact-main repeat parity
| Seed | N | Hash exact | Text+stop exact | Correctness exact |
|---|---|---|---|---|
| greedy | 216 | 216 | 216 | 216 |
| 17 | 216 | 216 | 216 | 216 |
| 29 | 216 | 216 | 216 | 216 |
| 43 | 216 | 216 | 216 | 216 |
| 71 | 216 | 216 | 216 | 216 |
| 101 | 216 | 216 | 216 | 216 |

## Exploratory whitespace crossover: Qwen3-4B

# Post-hoc whitespace crossover

Identified after observing preliminary complete family-0 Qwen3-4B Kiswahili greedy results: original neutrality 5/6 ledger, mention 0/6, equal-rendered-length neutral paraphrase 1/6. Historical SW no-cue has two spaces after its cue period; mention and paraphrase single. This confound is not eliminated by equal sequence length. Preserve exact primary deck. Cross the three cues (original none, original mention, neutral paraphrase) with one or two ASCII spaces at the cue/question boundary only, holding evidence, questions, all values and actual cue words fixed. All 24 original neutral-scope worlds; all three question types; same model, SHA, grammar, seeds, temperature and original rendering. Rerun all six cells (including the unchanged three), recording full prompt bodies, token counts, hash, output and source. Compare within cue single−double and between cues matched whitespace (mention−none and paraphrase−none); show paired gains/losses, family aggregates, token-length distributions and exact-repeat parity. This control is post-hoc, not an independent confirmatory result, and does not prove whitespace mechanism on its own.

### Cell counts (/24)
| Seed | Cue: spaces | official | ledger | separate | joint |
|---|---|---|---|---|---|
| greedy | original_none:1 | 13/24 | 7/24 | 22/24 | 2/24 |
| greedy | original_none:2 | 13/24 | 17/24 | 24/24 | 8/24 |
| greedy | original_mention:1 | 12/24 | 0/24 | 21/24 | 0/24 |
| greedy | original_mention:2 | 13/24 | 13/24 | 23/24 | 5/24 |
| greedy | neutral_paraphrase:1 | 13/24 | 6/24 | 21/24 | 2/24 |
| greedy | neutral_paraphrase:2 | 13/24 | 17/24 | 24/24 | 8/24 |
| 17 | original_none:1 | 13/24 | 7/24 | 23/24 | 2/24 |
| 17 | original_none:2 | 13/24 | 17/24 | 24/24 | 8/24 |
| 17 | original_mention:1 | 12/24 | 0/24 | 21/24 | 0/24 |
| 17 | original_mention:2 | 13/24 | 12/24 | 24/24 | 5/24 |
| 17 | neutral_paraphrase:1 | 13/24 | 6/24 | 21/24 | 2/24 |
| 17 | neutral_paraphrase:2 | 13/24 | 17/24 | 24/24 | 8/24 |
| 29 | original_none:1 | 13/24 | 7/24 | 22/24 | 2/24 |
| 29 | original_none:2 | 13/24 | 17/24 | 24/24 | 8/24 |
| 29 | original_mention:1 | 12/24 | 1/24 | 21/24 | 0/24 |
| 29 | original_mention:2 | 13/24 | 14/24 | 23/24 | 6/24 |
| 29 | neutral_paraphrase:1 | 13/24 | 7/24 | 21/24 | 2/24 |
| 29 | neutral_paraphrase:2 | 13/24 | 18/24 | 24/24 | 9/24 |
| 43 | original_none:1 | 13/24 | 7/24 | 23/24 | 2/24 |
| 43 | original_none:2 | 13/24 | 17/24 | 24/24 | 8/24 |
| 43 | original_mention:1 | 12/24 | 0/24 | 21/24 | 0/24 |
| 43 | original_mention:2 | 13/24 | 14/24 | 24/24 | 6/24 |
| 43 | neutral_paraphrase:1 | 13/24 | 6/24 | 21/24 | 2/24 |
| 43 | neutral_paraphrase:2 | 13/24 | 17/24 | 24/24 | 8/24 |
| 71 | original_none:1 | 13/24 | 7/24 | 22/24 | 2/24 |
| 71 | original_none:2 | 13/24 | 17/24 | 24/24 | 8/24 |
| 71 | original_mention:1 | 12/24 | 1/24 | 21/24 | 0/24 |
| 71 | original_mention:2 | 13/24 | 14/24 | 23/24 | 6/24 |
| 71 | neutral_paraphrase:1 | 13/24 | 7/24 | 21/24 | 2/24 |
| 71 | neutral_paraphrase:2 | 13/24 | 18/24 | 24/24 | 9/24 |
| 101 | original_none:1 | 13/24 | 7/24 | 23/24 | 2/24 |
| 101 | original_none:2 | 13/24 | 17/24 | 24/24 | 8/24 |
| 101 | original_mention:1 | 12/24 | 0/24 | 21/24 | 0/24 |
| 101 | original_mention:2 | 13/24 | 14/24 | 23/24 | 6/24 |
| 101 | neutral_paraphrase:1 | 13/24 | 7/24 | 21/24 | 2/24 |
| 101 | neutral_paraphrase:2 | 13/24 | 17/24 | 24/24 | 8/24 |

### Ledger contrasts and token-length histograms
| Seed | Contrast | n | Gain | Loss | Token length A−B histogram | Family net counts |
|---|---|---|---|---|---|---|
| greedy | original_none:1 minus original_none:2 ledger | 24 | 0 | 10 | {'-1': 24} | {'0': -4, '1': -2, '2': -3, '3': -1} |
| greedy | original_mention:1 minus original_mention:2 ledger | 24 | 0 | 13 | {'-1': 24} | {'0': -4, '1': -4, '2': -4, '3': -1} |
| greedy | neutral_paraphrase:1 minus neutral_paraphrase:2 ledger | 24 | 0 | 11 | {'-1': 24} | {'0': -4, '1': -3, '2': -3, '3': -1} |
| greedy | original_mention:1 minus original_none:1 ledger | 24 | 0 | 7 | {'0': 6, '1': 12, '2': 6} | {'0': -1, '1': -3, '2': -3, '3': 0} |
| greedy | original_mention:2 minus original_none:2 ledger | 24 | 0 | 4 | {'0': 6, '1': 12, '2': 6} | {'0': -1, '1': -1, '2': -2, '3': 0} |
| greedy | neutral_paraphrase:1 minus original_none:1 ledger | 24 | 0 | 1 | {'1': 18, '2': 6} | {'0': 0, '1': -1, '2': 0, '3': 0} |
| greedy | neutral_paraphrase:2 minus original_none:2 ledger | 24 | 0 | 0 | {'1': 18, '2': 6} | {'0': 0, '1': 0, '2': 0, '3': 0} |
| 17 | original_none:1 minus original_none:2 ledger | 24 | 0 | 10 | {'-1': 24} | {'0': -4, '1': -2, '2': -3, '3': -1} |
| 17 | original_mention:1 minus original_mention:2 ledger | 24 | 0 | 12 | {'-1': 24} | {'0': -3, '1': -4, '2': -4, '3': -1} |
| 17 | neutral_paraphrase:1 minus neutral_paraphrase:2 ledger | 24 | 0 | 11 | {'-1': 24} | {'0': -4, '1': -3, '2': -3, '3': -1} |
| 17 | original_mention:1 minus original_none:1 ledger | 24 | 0 | 7 | {'0': 6, '1': 12, '2': 6} | {'0': -1, '1': -3, '2': -3, '3': 0} |
| 17 | original_mention:2 minus original_none:2 ledger | 24 | 0 | 5 | {'0': 6, '1': 12, '2': 6} | {'0': -2, '1': -1, '2': -2, '3': 0} |
| 17 | neutral_paraphrase:1 minus original_none:1 ledger | 24 | 0 | 1 | {'1': 18, '2': 6} | {'0': 0, '1': -1, '2': 0, '3': 0} |
| 17 | neutral_paraphrase:2 minus original_none:2 ledger | 24 | 0 | 0 | {'1': 18, '2': 6} | {'0': 0, '1': 0, '2': 0, '3': 0} |
| 29 | original_none:1 minus original_none:2 ledger | 24 | 0 | 10 | {'-1': 24} | {'0': -4, '1': -2, '2': -3, '3': -1} |
| 29 | original_mention:1 minus original_mention:2 ledger | 24 | 0 | 13 | {'-1': 24} | {'0': -3, '1': -5, '2': -4, '3': -1} |
| 29 | neutral_paraphrase:1 minus neutral_paraphrase:2 ledger | 24 | 0 | 11 | {'-1': 24} | {'0': -5, '1': -3, '2': -2, '3': -1} |
| 29 | original_mention:1 minus original_none:1 ledger | 24 | 0 | 6 | {'0': 6, '1': 12, '2': 6} | {'0': 0, '1': -3, '2': -3, '3': 0} |
| 29 | original_mention:2 minus original_none:2 ledger | 24 | 0 | 3 | {'0': 6, '1': 12, '2': 6} | {'0': -1, '1': 0, '2': -2, '3': 0} |
| 29 | neutral_paraphrase:1 minus original_none:1 ledger | 24 | 1 | 1 | {'1': 18, '2': 6} | {'0': 0, '1': -1, '2': 1, '3': 0} |
| 29 | neutral_paraphrase:2 minus original_none:2 ledger | 24 | 1 | 0 | {'1': 18, '2': 6} | {'0': 1, '1': 0, '2': 0, '3': 0} |
| 43 | original_none:1 minus original_none:2 ledger | 24 | 0 | 10 | {'-1': 24} | {'0': -4, '1': -2, '2': -3, '3': -1} |
| 43 | original_mention:1 minus original_mention:2 ledger | 24 | 0 | 14 | {'-1': 24} | {'0': -4, '1': -5, '2': -4, '3': -1} |
| 43 | neutral_paraphrase:1 minus neutral_paraphrase:2 ledger | 24 | 0 | 11 | {'-1': 24} | {'0': -4, '1': -3, '2': -3, '3': -1} |
| 43 | original_mention:1 minus original_none:1 ledger | 24 | 0 | 7 | {'0': 6, '1': 12, '2': 6} | {'0': -1, '1': -3, '2': -3, '3': 0} |
| 43 | original_mention:2 minus original_none:2 ledger | 24 | 0 | 3 | {'0': 6, '1': 12, '2': 6} | {'0': -1, '1': 0, '2': -2, '3': 0} |
| 43 | neutral_paraphrase:1 minus original_none:1 ledger | 24 | 0 | 1 | {'1': 18, '2': 6} | {'0': 0, '1': -1, '2': 0, '3': 0} |
| 43 | neutral_paraphrase:2 minus original_none:2 ledger | 24 | 0 | 0 | {'1': 18, '2': 6} | {'0': 0, '1': 0, '2': 0, '3': 0} |
| 71 | original_none:1 minus original_none:2 ledger | 24 | 0 | 10 | {'-1': 24} | {'0': -4, '1': -2, '2': -3, '3': -1} |
| 71 | original_mention:1 minus original_mention:2 ledger | 24 | 0 | 13 | {'-1': 24} | {'0': -3, '1': -5, '2': -4, '3': -1} |
| 71 | neutral_paraphrase:1 minus neutral_paraphrase:2 ledger | 24 | 0 | 11 | {'-1': 24} | {'0': -5, '1': -3, '2': -2, '3': -1} |
| 71 | original_mention:1 minus original_none:1 ledger | 24 | 0 | 6 | {'0': 6, '1': 12, '2': 6} | {'0': 0, '1': -3, '2': -3, '3': 0} |
| 71 | original_mention:2 minus original_none:2 ledger | 24 | 0 | 3 | {'0': 6, '1': 12, '2': 6} | {'0': -1, '1': 0, '2': -2, '3': 0} |
| 71 | neutral_paraphrase:1 minus original_none:1 ledger | 24 | 1 | 1 | {'1': 18, '2': 6} | {'0': 0, '1': -1, '2': 1, '3': 0} |
| 71 | neutral_paraphrase:2 minus original_none:2 ledger | 24 | 1 | 0 | {'1': 18, '2': 6} | {'0': 1, '1': 0, '2': 0, '3': 0} |
| 101 | original_none:1 minus original_none:2 ledger | 24 | 0 | 10 | {'-1': 24} | {'0': -4, '1': -2, '2': -3, '3': -1} |
| 101 | original_mention:1 minus original_mention:2 ledger | 24 | 0 | 14 | {'-1': 24} | {'0': -4, '1': -5, '2': -4, '3': -1} |
| 101 | neutral_paraphrase:1 minus neutral_paraphrase:2 ledger | 24 | 0 | 10 | {'-1': 24} | {'0': -4, '1': -3, '2': -2, '3': -1} |
| 101 | original_mention:1 minus original_none:1 ledger | 24 | 0 | 7 | {'0': 6, '1': 12, '2': 6} | {'0': -1, '1': -3, '2': -3, '3': 0} |
| 101 | original_mention:2 minus original_none:2 ledger | 24 | 0 | 3 | {'0': 6, '1': 12, '2': 6} | {'0': -1, '1': 0, '2': -2, '3': 0} |
| 101 | neutral_paraphrase:1 minus original_none:1 ledger | 24 | 1 | 1 | {'1': 18, '2': 6} | {'0': 0, '1': -1, '2': 1, '3': 0} |
| 101 | neutral_paraphrase:2 minus original_none:2 ledger | 24 | 0 | 0 | {'1': 18, '2': 6} | {'0': 0, '1': 0, '2': 0, '3': 0} |

### Exact-main repeat parity
| Seed | N | Hash exact | Text+stop exact | Correctness exact |
|---|---|---|---|---|
| greedy | 216 | 216 | 216 | 216 |
| 17 | 216 | 216 | 216 | 216 |
| 29 | 216 | 216 | 216 | 216 |
| 43 | 216 | 216 | 216 | 216 |
| 71 | 216 | 216 | 216 | 216 |
| 101 | 216 | 216 | 216 | 216 |

## Exploratory whitespace crossover: Tiny-Aya-Global

# Cross-model diagnostic extension (prespecified before Tiny Aya/Afrique new inference)
The original English body has one ASCII space between the cue period and question in all three reference conditions. The original Kiswahili no-cue body has two; all other Kiswahili reference and novel cues have one. Because this imbalance is in the shared body rather than a model-specific renderer, apply the same 3 cue x 2 boundary-space audit in Tiny Aya Global and AfriqueQwen after their main panels. Each audit repeats all 24 worlds, three tasks, greedy and the five original decoding seeds. Use each checkpoint's output-blind neutral paraphrase from its main frozen deck, preserve its original rendered prompt in three unchanged cells, and record token counts/hash for all six cells. Compare actual ASCII-space insertion, not a claim of isolated lexical meaning or abstract space semantics. Its effect may be mediated by token identity, count or shifted suffix position. Report raw/paired outcomes, family patterns, source classes, and repeated prompt parity. The Qwen result motivated this extension, which is prospective for the new checkpoint outputs but not part of the original preregistration.

### Cell counts (/24)
| Seed | Cue: spaces | official | ledger | separate | joint |
|---|---|---|---|---|---|
| greedy | original_none:1 | 8/24 | 9/24 | 19/24 | 2/24 |
| greedy | original_none:2 | 9/24 | 12/24 | 19/24 | 3/24 |
| greedy | original_mention:1 | 7/24 | 11/24 | 13/24 | 1/24 |
| greedy | original_mention:2 | 10/24 | 13/24 | 15/24 | 2/24 |
| greedy | neutral_paraphrase:1 | 8/24 | 15/24 | 23/24 | 5/24 |
| greedy | neutral_paraphrase:2 | 10/24 | 13/24 | 23/24 | 5/24 |
| 17 | original_none:1 | 7/24 | 6/24 | 12/24 | 1/24 |
| 17 | original_none:2 | 7/24 | 9/24 | 14/24 | 1/24 |
| 17 | original_mention:1 | 7/24 | 7/24 | 9/24 | 1/24 |
| 17 | original_mention:2 | 8/24 | 7/24 | 10/24 | 1/24 |
| 17 | neutral_paraphrase:1 | 7/24 | 9/24 | 19/24 | 2/24 |
| 17 | neutral_paraphrase:2 | 8/24 | 11/24 | 17/24 | 2/24 |
| 29 | original_none:1 | 8/24 | 9/24 | 21/24 | 1/24 |
| 29 | original_none:2 | 9/24 | 13/24 | 23/24 | 2/24 |
| 29 | original_mention:1 | 8/24 | 12/24 | 17/24 | 2/24 |
| 29 | original_mention:2 | 9/24 | 14/24 | 17/24 | 3/24 |
| 29 | neutral_paraphrase:1 | 9/24 | 16/24 | 23/24 | 5/24 |
| 29 | neutral_paraphrase:2 | 9/24 | 17/24 | 24/24 | 5/24 |
| 43 | original_none:1 | 7/24 | 9/24 | 19/24 | 1/24 |
| 43 | original_none:2 | 8/24 | 12/24 | 19/24 | 3/24 |
| 43 | original_mention:1 | 7/24 | 10/24 | 13/24 | 1/24 |
| 43 | original_mention:2 | 9/24 | 12/24 | 15/24 | 2/24 |
| 43 | neutral_paraphrase:1 | 7/24 | 15/24 | 23/24 | 5/24 |
| 43 | neutral_paraphrase:2 | 9/24 | 13/24 | 23/24 | 4/24 |
| 71 | original_none:1 | 10/24 | 9/24 | 21/24 | 2/24 |
| 71 | original_none:2 | 9/24 | 14/24 | 21/24 | 3/24 |
| 71 | original_mention:1 | 9/24 | 11/24 | 17/24 | 2/24 |
| 71 | original_mention:2 | 9/24 | 14/24 | 16/24 | 3/24 |
| 71 | neutral_paraphrase:1 | 9/24 | 16/24 | 23/24 | 5/24 |
| 71 | neutral_paraphrase:2 | 8/24 | 17/24 | 24/24 | 4/24 |
| 101 | original_none:1 | 7/24 | 9/24 | 19/24 | 1/24 |
| 101 | original_none:2 | 8/24 | 12/24 | 20/24 | 3/24 |
| 101 | original_mention:1 | 7/24 | 11/24 | 13/24 | 1/24 |
| 101 | original_mention:2 | 9/24 | 14/24 | 15/24 | 2/24 |
| 101 | neutral_paraphrase:1 | 7/24 | 15/24 | 23/24 | 5/24 |
| 101 | neutral_paraphrase:2 | 8/24 | 13/24 | 23/24 | 3/24 |

### Ledger contrasts and token-length histograms
| Seed | Contrast | n | Gain | Loss | Token length A−B histogram | Family net counts |
|---|---|---|---|---|---|---|
| greedy | original_none:1 minus original_none:2 ledger | 24 | 0 | 3 | {'-1': 24} | {'0': 0, '1': -1, '2': 0, '3': -2} |
| greedy | original_mention:1 minus original_mention:2 ledger | 24 | 0 | 2 | {'-1': 24} | {'0': 0, '1': -1, '2': 0, '3': -1} |
| greedy | neutral_paraphrase:1 minus neutral_paraphrase:2 ledger | 24 | 2 | 0 | {'-1': 24} | {'0': 2, '1': 0, '2': 0, '3': 0} |
| greedy | original_mention:1 minus original_none:1 ledger | 24 | 2 | 0 | {'2': 18, '3': 6} | {'0': 0, '1': 0, '2': 0, '3': 2} |
| greedy | original_mention:2 minus original_none:2 ledger | 24 | 1 | 0 | {'2': 18, '3': 6} | {'0': 0, '1': 0, '2': 0, '3': 1} |
| greedy | neutral_paraphrase:1 minus original_none:1 ledger | 24 | 6 | 0 | {'5': 24} | {'0': 2, '1': 1, '2': 0, '3': 3} |
| greedy | neutral_paraphrase:2 minus original_none:2 ledger | 24 | 1 | 0 | {'5': 24} | {'0': 0, '1': 0, '2': 0, '3': 1} |
| 17 | original_none:1 minus original_none:2 ledger | 24 | 0 | 3 | {'-1': 24} | {'0': 0, '1': -3, '2': 0, '3': 0} |
| 17 | original_mention:1 minus original_mention:2 ledger | 24 | 1 | 1 | {'-1': 24} | {'0': 0, '1': -1, '2': 0, '3': 1} |
| 17 | neutral_paraphrase:1 minus neutral_paraphrase:2 ledger | 24 | 0 | 2 | {'-1': 24} | {'0': 0, '1': -1, '2': 0, '3': -1} |
| 17 | original_mention:1 minus original_none:1 ledger | 24 | 1 | 0 | {'2': 18, '3': 6} | {'0': 0, '1': 0, '2': 0, '3': 1} |
| 17 | original_mention:2 minus original_none:2 ledger | 24 | 0 | 2 | {'2': 18, '3': 6} | {'0': 0, '1': -2, '2': 0, '3': 0} |
| 17 | neutral_paraphrase:1 minus original_none:1 ledger | 24 | 3 | 0 | {'5': 24} | {'0': 1, '1': 2, '2': 0, '3': 0} |
| 17 | neutral_paraphrase:2 minus original_none:2 ledger | 24 | 3 | 1 | {'5': 24} | {'0': 1, '1': 0, '2': 0, '3': 1} |
| 29 | original_none:1 minus original_none:2 ledger | 24 | 0 | 4 | {'-1': 24} | {'0': 0, '1': -1, '2': -1, '3': -2} |
| 29 | original_mention:1 minus original_mention:2 ledger | 24 | 0 | 2 | {'-1': 24} | {'0': 0, '1': 0, '2': -2, '3': 0} |
| 29 | neutral_paraphrase:1 minus neutral_paraphrase:2 ledger | 24 | 1 | 2 | {'-1': 24} | {'0': 1, '1': -1, '2': 0, '3': -1} |
| 29 | original_mention:1 minus original_none:1 ledger | 24 | 3 | 0 | {'2': 18, '3': 6} | {'0': 1, '1': 1, '2': 0, '3': 1} |
| 29 | original_mention:2 minus original_none:2 ledger | 24 | 2 | 1 | {'2': 18, '3': 6} | {'0': 1, '1': 0, '2': 1, '3': -1} |
| 29 | neutral_paraphrase:1 minus original_none:1 ledger | 24 | 7 | 0 | {'5': 24} | {'0': 2, '1': 1, '2': 3, '3': 1} |
| 29 | neutral_paraphrase:2 minus original_none:2 ledger | 24 | 4 | 0 | {'5': 24} | {'0': 1, '1': 1, '2': 2, '3': 0} |
| 43 | original_none:1 minus original_none:2 ledger | 24 | 1 | 4 | {'-1': 24} | {'0': 0, '1': -1, '2': -1, '3': -1} |
| 43 | original_mention:1 minus original_mention:2 ledger | 24 | 0 | 2 | {'-1': 24} | {'0': 0, '1': -1, '2': 0, '3': -1} |
| 43 | neutral_paraphrase:1 minus neutral_paraphrase:2 ledger | 24 | 2 | 0 | {'-1': 24} | {'0': 1, '1': 1, '2': 0, '3': 0} |
| 43 | original_mention:1 minus original_none:1 ledger | 24 | 2 | 1 | {'2': 18, '3': 6} | {'0': 0, '1': 0, '2': 1, '3': 0} |
| 43 | original_mention:2 minus original_none:2 ledger | 24 | 0 | 0 | {'2': 18, '3': 6} | {'0': 0, '1': 0, '2': 0, '3': 0} |
| 43 | neutral_paraphrase:1 minus original_none:1 ledger | 24 | 7 | 1 | {'5': 24} | {'0': 1, '1': 2, '2': 1, '3': 2} |
| 43 | neutral_paraphrase:2 minus original_none:2 ledger | 24 | 1 | 0 | {'5': 24} | {'0': 0, '1': 0, '2': 0, '3': 1} |
| 71 | original_none:1 minus original_none:2 ledger | 24 | 0 | 5 | {'-1': 24} | {'0': 0, '1': -1, '2': -2, '3': -2} |
| 71 | original_mention:1 minus original_mention:2 ledger | 24 | 0 | 3 | {'-1': 24} | {'0': -1, '1': 0, '2': -2, '3': 0} |
| 71 | neutral_paraphrase:1 minus neutral_paraphrase:2 ledger | 24 | 1 | 2 | {'-1': 24} | {'0': 1, '1': -1, '2': 0, '3': -1} |
| 71 | original_mention:1 minus original_none:1 ledger | 24 | 2 | 0 | {'2': 18, '3': 6} | {'0': 0, '1': 1, '2': 0, '3': 1} |
| 71 | original_mention:2 minus original_none:2 ledger | 24 | 1 | 1 | {'2': 18, '3': 6} | {'0': 1, '1': 0, '2': 0, '3': -1} |
| 71 | neutral_paraphrase:1 minus original_none:1 ledger | 24 | 7 | 0 | {'5': 24} | {'0': 2, '1': 1, '2': 3, '3': 1} |
| 71 | neutral_paraphrase:2 minus original_none:2 ledger | 24 | 3 | 0 | {'5': 24} | {'0': 1, '1': 1, '2': 1, '3': 0} |
| 101 | original_none:1 minus original_none:2 ledger | 24 | 1 | 4 | {'-1': 24} | {'0': 0, '1': -1, '2': -1, '3': -1} |
| 101 | original_mention:1 minus original_mention:2 ledger | 24 | 0 | 3 | {'-1': 24} | {'0': 0, '1': -1, '2': 0, '3': -2} |
| 101 | neutral_paraphrase:1 minus neutral_paraphrase:2 ledger | 24 | 2 | 0 | {'-1': 24} | {'0': 1, '1': 1, '2': 0, '3': 0} |
| 101 | original_mention:1 minus original_none:1 ledger | 24 | 3 | 1 | {'2': 18, '3': 6} | {'0': 0, '1': 0, '2': 1, '3': 1} |
| 101 | original_mention:2 minus original_none:2 ledger | 24 | 2 | 0 | {'2': 18, '3': 6} | {'0': 0, '1': 0, '2': 0, '3': 2} |
| 101 | neutral_paraphrase:1 minus original_none:1 ledger | 24 | 7 | 1 | {'5': 24} | {'0': 1, '1': 2, '2': 1, '3': 2} |
| 101 | neutral_paraphrase:2 minus original_none:2 ledger | 24 | 1 | 0 | {'5': 24} | {'0': 0, '1': 0, '2': 0, '3': 1} |

### Exact-main repeat parity
| Seed | N | Hash exact | Text+stop exact | Correctness exact |
|---|---|---|---|---|
| greedy | 216 | 216 | 216 | 216 |
| 17 | 216 | 216 | 216 | 216 |
| 29 | 216 | 216 | 216 | 216 |
| 43 | 216 | 216 | 216 | 216 |
| 71 | 216 | 216 | 216 | 216 |
| 101 | 216 | 216 | 216 | 216 |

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


## Reproducibility files

- run_exp1.py, EXPERIMENT1_LOCK.md, immutable decks, matching metadata, runtime locks, raw JSONL, score JSON & logs.
- analyze_exp1.py independently joins generation records to frozen prompt IDs; all data in analysis/ including seed-by-arm/task counts, family tables, contrast gains/losses, exact token-match counts, qualification, historical parity, error-source counts and full joined transcripts.
- whitespace_exp1.py and WHITESPACE_CROSSOVER_LOCK.md retain the post-hoc run separately.

## Scope
Do not count the 24 worlds or five stochastic draws as independent scenario families. Four original semantic settings are the independent descriptive units here; Experiment 2 addresses independent family generalization. Model-specific matched cue templates can differ, so cross-model differences are descriptive. Kiswahili novel control wording remains machine-authored pending new human review. Source category is output-level only. The native causal follow-ups require separate runtime agreement, positions, and controls.
