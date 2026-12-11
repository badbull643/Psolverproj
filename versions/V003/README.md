# Shape of a Problem — V3 direct-logit smoke test

This is a NEW folder/experiment. Do not overwrite V1/V2. V3 is a small mechanism test on three sparse Boolean invariant instances. No language-model inference was run in the development environment. All arms use the same forced binary-digit grammar, not free-form reasoning. There are 15 local runs, each capped at 48 next-token logit queries (720 queries maximum; actual evaluated tokens and elapsed time vary with prefill and backtracking). The runner uses the existing Qwen2.5:7b GGUF, without Ollama's generate endpoint. A model-free baseline is included.

## Quick Windows start

1. Extract this archive to a new folder and open PowerShell there. Offline checks need Python 3.10+ and no dependencies:

   ```powershell
   python v3.py selftest
   python v3.py solver
   python v3.py locate
   ```

   `locate` resolves the Ollama manifest at `%USERPROFILE%\.ollama\models\manifests\registry.ollama.ai\library\qwen2.5\7b` (or `OLLAMA_MODELS`), finds its model layer and hashes the actual GGUF. If it cannot find your model, supply `--model "C:\path\to\model.gguf"` for locate, preflight and run. Do not rename, copy or alter the Ollama blob. The model tag's manifest fingerprint is not the same as the blob SHA256; V3 records the latter.

2. Direct access requires `llama-cpp-python`. Your earlier traceback showed Python 3.14; official prebuilt CUDA wheels documented at the time of development target Python 3.10–3.12, so use Python 3.12 in a separate virtual environment. Check installed versions with `py -0p`. If missing, install Python 3.12 (e.g. `winget install -e --id Python.Python.3.12`). Open a new terminal if required. Then:

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install --upgrade pip
   nvidia-smi
   ```

   Choose the GPU wheel appropriate to your hardware/driver. For example, **only if CUDA 12.4 is supported**:

   ```powershell
   .\.venv\Scripts\python.exe -m pip install --only-binary=:all: llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cu124
   ```

   Official installation guidance and wheel variants: https://github.com/abetlen/llama-cpp-python#installation . Wheel availability and compatibility vary; do not start a lengthy source build for this smoke test. If GPU installation fails, send the exact error and `nvidia-smi` output. A CPU-only build is optional (use the official CPU wheel index and `--gpu-layers 0` consistently); it may be much slower. Do not mix GPU/CPU runs in the same result folder.

3. Quit Ollama from the Windows tray to free GPU memory. Do not delete its model files. Run the real-backend preflight:

   ```powershell
   .\.venv\Scripts\python.exe v3.py preflight
   ```

   This checks the GGUF digest (when named as an Ollama blob), single-token encoding of 0 and 1, finite raw logits and a KV-prefix rollback check against a fresh evaluation. `--gpu-layers -1` is default, requesting full offload. If you use `--model` or `--gpu-layers`, use the same arguments on every subsequent run. The direct adapter is source-checked against the documented API but not tested on an actual GGUF here. Stop and report any preflight failure.

4. ONLY if preflight passes:

   ```powershell
   .\.venv\Scripts\python.exe v3.py run
   ```

   No repeated JSON generation, no large completion requests. Each decision receives Qwen's actual raw logits for the two permitted digit tokens. Every model arm has the same 48-logit-query cap. Results are saved after each completed task/arm. Ctrl+C can interrupt; rerun with identical settings to resume completed rows. The interrupted in-flight row is not counted or saved. Do not change the frozen protocol or sampler while the run is in progress. A preflight failure is not a mathematical failure.

5. Upload `v3_local_generations.jsonl`, `v3_local_manifest.json`, `v3_local_summary.json` (if completed) and `v3_local_solver.json` (from the solver command). If you stop early, just send the files that exist. Do not upload the model blob.

## Conditions

- A: binary-grammar autoregressive sampling, check only complete leaves, restart after failure.
- B: sampled DFS frontier, check only complete leaves, no repeated prefixes or leaves.
- C: same sampled DFS, sound prefix masks (weight, GF(2) inconsistency, disjoint odd-equation bound).
- D: C plus soft score penalty `1.5 * lower_bound_final_weight`.
- E: same prefix masks, best-first priority `negative log model probability + 1.5 * weight lower bound - 1.5 * depth`. Not classical admissible A*.
- S: model-free uniform scores with D's controller, plus separate exact support enumeration; `solver` runs these. S is not a Qwen condition.

Primary comparison C vs B isolates certified prefix checks on the same search controller. D vs C tests score shaping. E vs D changes the controller and scoring aggregation, so cannot isolate a single causal factor. A vs B changes restart versus frontier. All conditions are restricted to coefficient decisions, not unconstrained natural language. Budget is logit queries, not FLOPs, tokens or seconds. Record forward tokens and wall time for cost analysis. `engine_ns` measures feasibility/replay and final checks, not every controller operation; `wall_ns` includes controller and tracing, excludes initialization/reset/tokenization before each run, model loading and preflight. No claim of equivalent compute across arms.

## Files and reproduction

`protocol.json` and `PROTOCOL.sha256` freeze three generated sparse XOR systems, arm order, seeds and budget. `freeze.py` documents how tasks were created; do NOT rerun during an experiment. `v3.py` is the runner; `test_v3.py` uses exhaustive independent sparse support enumeration and checks all prefixes; `diagnostics.py` analyses wasted expansions via an offline viability oracle never available to the decoder. `offline_results.json`, `offline_traces.jsonl`, `offline_diagnostics.json`, `selftest.log`, `solver_baseline_offline.json` are offline evidence, not Qwen results. `RESEARCH_REPORT.md` documents proofs and limitations. `CLAIM_LEDGER.tsv` records the new claims. Earlier checkpoints are unchanged.

For reproduction without Qwen: `python v3.py selftest` then `python diagnostics.py`. Timing values vary. The toy logits are deliberately simple distributions and cannot establish empirical LLM improvement. The three tasks have one, one and three solutions, and a model-free solver can solve all three. This is a necessary mechanism test, not a meaningful general-reasoning benchmark.
