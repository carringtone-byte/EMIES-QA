# Data files and schema

These are synthetic, authored meter-log tasks: not medical records, and not a collection of real patients. English and Kiswahili are paired prompt variants. The Kiswahili prompts received internal human validation by two Haki marketing staff members, as reported by the author. No completed reviewer-level forms are included. Preserve the exact historically frozen prompts and model outputs.

| Export | Rows | Meaning |
|---|---:|---|
| [`transcripts.jsonl.gz`](transcripts.jsonl.gz) | 57,260 | 54,240 panel outputs + baseline/wording, pilot, developmental and numeric follow-up records |
| [`matched_native_transcripts.jsonl.gz`](matched_native_transcripts.jsonl.gz) | 904 | 452 English archived replays and 452 draft Kiswahili free-response records; not independent replications |
| `../archive/windows/resolution/confirmation_followup/kisw_fresh_digit_deck.json` | 904 | Canonical numeric bilingual deck; 452 per language (432 core + 20 controls) |

Each compressed JSONL record has these fields:

| Key | Type / meaning |
|---|---|
| `assay`, `checkpoint`, `mode`, `row_id` | string/numeric mode; composite generation identifier (same row repeated across checkpoints/seeds) |
| `language` | `en` or `sw` |
| `prompt_body` | Exact authored body, without native wrapper |
| `user_message_with_examples`, `assistant_prefill` | numeric interface only; worked examples and answer prefix |
| `rendered_prompt` | Qwen rows for which exact serialized prompt was reconstructed and checked against hash |
| `gold` | Expected answer string/number; `0` marks unknown in numeric interface |
| `raw_completion`, `stop` | Unaltered model reply and termination code |
| `parsed_answer`, `correct` | Independent strict parser output and correctness flag; null for unparseable outputs |
| `deck_metadata`, `run_metadata` | Frozen scenario and original runtime row values, including prompt-render hash if available |

A record is not a new independent authored question. Join on `(assay,checkpoint,mode,row_id)` rather than pooling model/seed repeats. The strict scorer counts only normal stop (`eos`/`word`) plus expected answer syntax; cap or invalid formatting is not a correct answer. Use `reproduce.py`, not an informal regex on the raw response. The native SW free-response parser recognizes `haijulikani`; digit-only scoring is separate.

```python
import gzip, json
with gzip.open('data/transcripts.jsonl.gz', 'rt', encoding='utf-8') as f:
    row = json.loads(next(f))
    print(row['prompt_body'], row['raw_completion'], row['gold'], row['stop'])
```

Example and canonical file hashes are checked by the public evidence manifest. See [artifact map](../docs/ARTIFACT_MAP.md) for full raw arrays and stage-specific record definitions. Do not modify frozen decks to correct language after scoring; any proposed future alternative is a separate version.