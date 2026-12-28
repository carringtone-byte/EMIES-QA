# Standalone demonstration

Use [evidence_scope_demo.ipynb](evidence_scope_demo.ipynb) in Google Colab or Jupyter. It embeds the original study's data and code, so no auxiliary files or credentials are required. For public GitHub viewers, choose the repository notebook in Colab's GitHub picker. Anonymous reviewers can download the single notebook file and open it in Colab without identifying the repository.

- **Archived analysis**: set both `RUN_BEHAVIOR` and `RUN_MECHANISTIC` to `False`; no model downloads.
- **Fresh behavior**: 136 prespecified prompts by default; `FULL_PANEL=True` selects 904. The live GGUF is approximately 491 MB.
- **Mechanistic example**: reciprocal patching and signed attribution on one held-out pair; native weights approximately 1 GB. The reduced CPU scan is not the full GPU grid.
- **Extended experiments**: the notebook summarises their archived findings but does not execute the large follow-up inference runs.

The [original notebook filename](ACME_Paper_III_Standalone_Colab.ipynb) remains available for existing links. Both notebook editions use the identical executable cells and frozen data. See the [reproduction instructions](../docs/REPRODUCING.md).
