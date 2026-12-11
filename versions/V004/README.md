# Argument V4 — local experiment

No new model download or Python/CUDA installation. Use the SAME Python 3.12 virtual environment that passed V3-safe, with llama-cpp-python 0.3.4. Quit Ollama before direct inference to free VRAM. Extract into a new sibling folder next to `Shape_of_a_Problem_Decoding_V3_Checkpoint`; keep all files together. Open PowerShell in this new V4 folder. If your V3 folder has a different name, adjust the path below.

```powershell
$py = "..\Shape_of_a_Problem_Decoding_V3_Checkpoint\.venv\Scripts\python.exe"
& $py v4.py selftest
& $py v4.py solver
& $py v4.py run
```

`run` performs native backend preflight automatically (so no separate preflight necessary). `selftest` and `solver` are offline, standard-library only. `run` uses your existing Qwen GGUF via its Ollama manifest, checks its exact V3 fingerprint and tests cache vs fresh logits with tolerance 0.05. If the cache check fails before any runs, use `& $py v4.py run --fresh`; this is slower. Send other errors instead of reinstalling software. `--model PATH` allows specifying the same GGUF explicitly; fingerprint must match. `--gpu-layers 0` is an optional CPU diagnostic only, not the intended main experiment.

The experiment has 5 tasks × 4 model conditions, at most eight action selections per run. The model generates one digit representing an action, not a full answer. Online arms append certified receipts to the ongoing context. There is no rollback or separate HTTP request. The number of evaluated model tokens includes prompt and mathematical receipts and exceeds the number of action queries. Do not change settings or protocol. No claim about runtime on your PC before execution.

Every completed row is appended and flushed. You can stop with Ctrl+C and rerun the same command with identical settings; prior rows are replayed and the frozen schedule resumes. A partial final JSONL line is rejected rather than silently ignored; preserve it and ask for recovery if this happens. No model weights need to be shared.

Upload after completion (or after stopping):
- `v4_local_generations.jsonl`
- `v4_local_summary.json`
- `v4_local_manifest.json`
- `v4_local_solver.json`

Optional local audit: `& $py analyse.py` (writes v4_analysis.json). This checks logs and exact proof certificates without GPU inference. The uploaded log/manifest, not the offline toy simulations, will be the evidence for V4 real-model performance.

`offline_results.json`, `offline_trials.jsonl`, `offline_solver.json`, `verification.json`, and `selftest.log` describe the actual offline tests performed in the assistant environment. They contain no real V4 model generations. `freeze.py` records how the protocol was authored; do not rerun it to change a live experiment. `v3_reference.py` is the unchanged V3-safe adapter source, included for provenance and used for model location/hash only. All earlier checkpoints remain unchanged.
