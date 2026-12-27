# Reproduce the English six-arm development pilot

- Inspect `pilot_lock.json` and `runtime.json`, then compare SHA-256 hashes for both decks.
- Inspect `pilot_design_audit.json`: independent text-derived key calculation for 864 core rows and structural slot check; tokenizer result refers to standalone slot text with a leading space in the archived Qwen tokenizer.
- The archived reference is the exact 24-row subset used for the legacy comparison. The new legacy outputs are separate from the 884 new pilot outputs.
- Recompute the score using a fresh copy of the folder. Rename or move `pilot_scores.json` before running `python run_pilot.py score` because the script never overwrites it. Then run `python report_pilot.py`. No weights are needed for analysis.
- To repeat inference, use a fresh copy with the exact Qwen weight at the parent path, matching llama-server executable, Windows Vulkan1 and model hash in the lock. Move the two captured response files aside first. Run `python run_pilot.py run`. The runner checks input hashes and requires the recorded server build. No weights are distributed here.
- The authoring brief is unsent. Results belong to development; the four fixtures are not independent authors, and the package makes no training-seed or bilingual claim.
