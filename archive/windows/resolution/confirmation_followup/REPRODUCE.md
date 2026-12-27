# Narrow Paper III reproducibility bundle

This archive preserves the matched English half-grid and draft Kiswahili grid, raw response logs (including terminal stops and caps), model and prompt manifests, a balanced direct-source bridge, and the five genuine training seeds of the external frozen-Qwen role classifier plus shuffled-label controls. The original Qwen3 English outputs are copied as references, not new inference. The near-full English pilot and original routing deck were delivered separately; the archived matched subset suffices for the analyses in this bundle.

## Rescoring

Use Python 3.11 or later. Run from the extracted root:

    python score_matched_language.py
    python summarize_followup.py
    python append_bilingual_summary.py

The second command builds the English/checkpoint/seed report; the third appends the validated-by-code structural bilingual tables. No network or model weights are needed to rescore. To reproduce the training of the external readout install NumPy, set one fixed BLAS thread count, then run:

    python fit_readouts.py

The NPZ contains float32 feature vectors in frozen deck order. The five seeds initialize and train readout weights; they are not seeds for Qwen model training. The fixture maps five external role predictions to candidate values, so the readout is not an unconstrained text generator.

For fresh generation, use the documented checkpoint hashes, native templates, caps and build flags in the JSON runtime manifests. Inference scripts expect the research project folder layout and local weights; weights are not redistributed. A successful software rescore is not independent inference replication. No independent Kiswahili reviewer was contacted. Do not treat the authored translations as adjudicated bilingual stimuli or infer a language mechanism from differences between these prompt decks.

