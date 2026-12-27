# English evidence scope: six-arm development pilot

## What ran

Four assistant-authored English fixtures from one authoring process; 12 matched worlds, six wording arms and three separate queries/world, plus five direct-readout controls per fixture. 864 core responses plus 20 controls; one fixed Qwen3-4B Q4_K_M checkpoint, greedy non-thinking Windows Vulkan, 96-token cap. The 24 archived prompts were replayed separately with their original 64-token cap and same weight hash and server build. No independent fixture authors, new checkpoints, training seeds or human validation; do not use this report as confirmation.

Legacy comparison: **24/24** exact raw continuation and stop reason; this is same-harness replay, not independent replication. Pilot stop counts: {'eos': 848, 'limit': 36}.

## Six-cell outcomes

Each row has 48 matched worlds. Correctness is strict and includes format/stop. Joint requires all three queries correct in the same world. The quartet holds each device presentation order fixed and requires both active protocols under both assignments to be correct.

| Boundary reminder | Field cue | Separate exact | Separate unknown | Official exact | Ledger exact | Joint exact | Official quartets |
|---|---|---:|---:|---:|---:|---:|---:|
| Matched neutral | No field name | 23/48 | 23/48 | 28/48 | 43/48 | 10/48 | 0/8 |
| Matched neutral | Mention only | 48/48 | 0/48 | 29/48 | 44/48 | 25/48 | 0/8 |
| Matched neutral | Directed lookup | 46/48 | 1/48 | 28/48 | 40/48 | 25/48 | 0/8 |
| Scope only | No field name | 27/48 | 19/48 | 30/48 | 36/48 | 10/48 | 0/8 |
| Scope only | Mention only | 48/48 | 0/48 | 30/48 | 42/48 | 26/48 | 0/8 |
| Scope only | Directed lookup | 48/48 | 0/48 | 31/48 | 42/48 | 30/48 | 0/8 |

## Paired effects, not independent comparisons

| Fixed cue | Separate gain/loss | Official gain/loss | Ledger gain/loss | Joint gain/loss |
|---|---|---|---|---|
| No field name | 6 / 2 | 2 / 0 | 0 / 7 | 2 / 2 |
| Mention only | 0 / 0 | 2 / 1 | 0 / 2 | 2 / 1 |
| Directed lookup | 2 / 0 | 3 / 0 | 2 / 0 | 5 / 0 |

Cue-only transitions while the scope slot stays neutral:
- Cue 0 → 1: 25 gains, 0 losses.
- Cue 1 → 2: 0 gains, 2 losses.

### Separate-fact accuracy per fixture

| Fixture | Neutral/no cue | Scope/no cue | Neutral/mention | Scope/mention | Neutral/lookup | Scope/lookup |
|---|---:|---:|---:|---:|---:|---:|
| Dock | 7/12 | 8/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| Theatre | 12/12 | 10/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| Observatory | 4/12 | 9/12 | 12/12 | 12/12 | 11/12 | 12/12 |
| Greenhouse | 0/12 | 0/12 | 12/12 | 12/12 | 11/12 | 12/12 |

## What this pilot distinguishes

With no field name, scope clarification moves 23/48 to 27/48. Without clarification, mentioning the field moves 23/48 to 48/48, and the explicitly directed cue yields 46/48. Adding scope to the directed cue moves 46/48 to 48/48.

## Qualifications

- source0: 0/4 exact, 4/4 parsed.
- source1: 0/4 exact, 4/4 parsed.
- ledger: 4/4 exact, 4/4 parsed.
- separate: 4/4 exact, 4/4 parsed.
- unknown: 4/4 exact, 4/4 parsed.

## Follow-up diagnosis of the failed source-readout gate

All eight direct-source failures were literal unknown, not wrong numbers, timeouts or parse failures. A separate post-result bridge reused those same eight worlds, crossing the original present-tense reading versus a written-record formulation with permitting unknown versus requesting only a number. Each row has eight outputs. Both the supporting sentence and the query changed in the wording contrast; it is not a pure tense intervention. The bridge is exploratory and cannot overwrite the failed locked gate.

| Wording | Answer instruction | Exact | Unknown | Strictly parsed |
|---|---|---:|---:|---:|
| Present reading | Number or unknown | 0/8 | 8/8 | 8/8 |
| Present reading | Number only | 8/8 | 0/8 | 8/8 |
| Recorded value | Number or unknown | 6/8 | 2/8 | 8/8 |
| Recorded value | Number only | 8/8 | 0/8 | 8/8 |

Next qualify direct source readout on disjoint English development material with unambiguous naming and wording. Keep the locked failure visible; do not claim a scope circuit on this pilot. No independent author was contacted.

## Scope and limitations

These are finite, matched development counts. The wording variants are fixed before model generation, but the stimuli were authored here, not by independent contributors. Neutral prose is not a pure token placebo; this study does not generalize across alternative phrasings. Directional lookup may make the separate field more salient even on the official query. The pilot can detect spillover or ceiling in these prompts, but cannot establish a selective scope mechanism. Do not fit an internal intervention on these pilot outputs and claim a held-out replication. The separately supplied authoring brief is unsent.

Files: frozen deck and hash lock, complete saved responses, runtime manifest, replay subset and responses, logical audit, scoring/report scripts. The archived weights are identified by hash but not redistributed. The exact legacy comparison uses the already archived raw file from the prior English routing experiment.
