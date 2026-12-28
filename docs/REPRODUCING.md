# Reproducing the experiments

## 1. Archived verification (standard-library Python 3.11+)

From repository root:

```sh
python reproduce.py --output runs/archived_scores.json
python audit_native_patching.py
python audit_additional_patching.py
python -m unittest discover -s tests
python run_demo.py archived
```

No model, network, packages, service or GPU. For fresh transcript exports, add `--transcripts runs/transcripts.jsonl.gz --matched-transcripts runs/matched_native_transcripts.jsonl.gz`. Compare decoded JSON, not gzip container timestamps. The scorer independently recomputes correctness and checks stored scores, row alignment, and exact prompt hashes where available. The public manifest checks distributed evidence, not original private ZIPs. This is not fresh inference.

## 2. External rank-four readouts (CPU, no model)

```sh
python -m pip install -r requirements/readouts.txt
python refit_heads.py --model all
```

English-only five-role targets, 360 training / 72 held-out examples in disjoint authored families, five head initialization seeds plus five label-permutation controls per checkpoint. All saved readout predictions match exactly; independent refit bitwise hashes vary across environments. The base model is not retrained. See `results/refit_verification.txt`. `--model` accepts a saved directory stem (e.g. `Qwen2_5-0_5B`).

## 3. Fresh behavioral demonstration (136 rows)

Open the [self-contained notebook](../notebooks/evidence_scope_demo.ipynb) in Google Colab and Run all. No data uploads, API keys, repository clone, or manual model files. Set both RUN flags False for archived analysis only. The default sample uses 40 qualification and 96 neutral-scope paired ledger rows; FULL_PANEL=True runs 904.

The CLI verifies exact upstream GGUF SHA-256 and llama.cpp b12602/418fe97b5, starts a loopback-only server, uses the strict digit grammar and prompt render, shuts down the server, and emits exact raw responses, termination reasons and paired scores in a new empty directory. Obtain the [publisher GGUF](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF) and [runtime build](https://github.com/ggml-org/llama.cpp/releases/tag/b12602) separately. Set paths below, or use `--download` explicitly to fetch the 491 MB verified GGUF. Windows Vulkan can set `--backend vulkan --vulkan-device Vulkan1`; CPU is default. Use `--dry-run` to check bytes, build and subset without starting a server.

```sh
python run_demo.py behavior --weights models/Qwen2.5-0.5B-Instruct-Q4_K_M.gguf --server /path/to/llama-server --output runs/behavior
```

The launcher matched 136/136 Windows Vulkan raw strings and stops and 136/136 prompt hashes. Fresh Linux CPU matched 125/136 output strings/stops. The two runtime conditions are distinct; report differences rather than silently substituting fresh outputs for the paper's archive.

## 4. Native mechanistic sample

Install an appropriate PyTorch wheel via [official guidance](https://pytorch.org/get-started/locally/). The verified smoke used PyTorch 2.6.0 CPU and Transformers 4.57.6. `requirements/native.txt` pins other direct dependencies; torch is deliberately platform-specific. The native model uses [pinned Qwen2.5-0.5B revision](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775), exact model.safetensors digest, local trusted model family (`trust_remote_code=False`). Provide a local model directory or use explicit `--download`. Colab provides PyTorch and installs the pinned direct dependencies.

```sh
python -m pip install -r requirements/native.txt
python run_demo.py native --native-model models/qwen05 --device cpu --quick --output runs/native_quick
python run_demo.py native --native-model models/qwen05 --device cuda --full-native --output runs/native_full
```

CPU defaults to one midpoint and one position, wider-local shortlist 2; CUDA defaults to eight midpoint nodes, three positions, shortlist 8 / wider-local 10. Full CPU is slow. Outputs include candidate termination scores, self/full controls, signed path closure, exact mask budgets and token credits. Full eight-node fresh standalone GPU scan has not yet been recorded; all historical native grids were independently rescored. Reduced smoke does not establish integrated closure accuracy.

## 5. Historical full-panel implementation

Runtime JSON and historical scripts preserve settings, weights, formats, seeds, prompts, masks and outcomes. Historical scripts assume the original research layout; inspect them and use a disposable working copy. The candidate's Windows `archive/windows/resolution/confirmation_followup/run_primary_model_panel.py` supports `ACME_MODEL_DIR`, `ACME_OUTPUT_DIR` and `ACME_LLAMA_SERVER` environment variables and checks logged known weight digests. Place checkpoint files under the names in `docs/checkpoint_registry.json`, choose an empty output directory, match runtime/build and platform. Other native and legacy runners may require additional layout setup. Do not run them over the frozen archive. The supported portable example is Qwen2.5-0.5B; other fresh runs are not independently tested here.

[Checkpoint registry](checkpoint_registry.json) · [Artifact map](ARTIFACT_MAP.md) · [License status](LICENSE_STATUS.md)
## Individual seed tables

`python export_seed_results.py` regenerates three CSVs (100 individual decoding checkpoint/language/seed results, 600 individual six-arm counts, 100 readout fit outcomes). It verifies the published mean/sample SDs and qualification counts against the exact five outcomes, and independently recomputes held-out readout scores from archived prediction vectors and oracle labels.


## Extended experiments

See the [extended experiment guide](../extended_experiments/README.md) for archive verification, family-level analyses, and prospective intervention tests. Run regeneration in a disposable checkout.
