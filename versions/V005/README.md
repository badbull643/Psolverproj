# Shape of a Problem — Concept V5

## Run on your existing Windows machine

Extract the archive to its own directory (for example in Downloads). There is no need to move it into D:\ShapeOfProblem. Open PowerShell in the extracted directory. Use the Python environment that completed V4, not the system Python. If it is in the location established previously:

```powershell
& "D:\ShapeOfProblem\venv\Scripts\python.exe" v5.py selftest
& "D:\ShapeOfProblem\venv\Scripts\python.exe" v5.py solver
& "D:\ShapeOfProblem\venv\Scripts\python.exe" v5.py run
```

No new packages are required. The selftest and solver use only the standard library. The run requires the same llama-cpp-python 0.3.4 CUDA backend and exact Qwen2.5 7B GGUF as V3/V4. Close Ollama to free VRAM first. The default model location is the Ollama qwen2.5:7b manifest. If it is elsewhere, set `OLLAMA_MODELS` or add `--model "path-to-gguf"`. The file hash must match the frozen protocol. The runner checks all 25 letter/period tokens are exact single tokens; it does not silently change grammar. Context is 4096, not truncated. Backend preflight compares cached and fresh chunk evaluation, tolerance 0.05. The actual Windows GPU was not available during development; the adapter tests use a deterministic mock only. If preflight fails before creating a manifest, retry with `run --fresh`. If a manifest already exists, use a newly extracted folder to change evaluation mode. Fresh replay is more costly. Do not mix configurations in one folder. Normal interruption between completed runs can be resumed with the same command (completed records are replay checked); a torn final JSONL line is not silently discarded.

35 scheduled model runs, 16 features per run, at most 5 character decisions per feature, maximum 2,800 raw next-token queries (forced tokens skip the probability query). Prompt and receipt processing adds further compute. No wall-time estimate promised. Model outputs use a deliberately forced single-letter token grammar; they are not unrestricted natural-language generations.

Send back these four files after completion:
- `v5_local_generations.jsonl`
- `v5_local_summary.json`
- `v5_local_manifest.json`
- `v5_local_solver.json`

Optional: `v5_local_preflight.json`. `python analyse.py` can replay completed local logs, check hashes and compare model-free planners without loading the model. Do not send the model or entire environment. `offline_solver.json` contains the already executed reference planner results from the development machine. `solver` regenerates these for the user's machine and outputs the new local timings. `offline_simulations_summary.json` and `offline_simulations.jsonl` are artificial-logit experiments, not Qwen runs. `protocol_initial.json` and `initial_baselines.json` preserve the pre-amendment experiment; final `protocol.json` and SHA freeze the local run. `references.json` is audit-only and never read by the inference prompt/controller. `freeze.py` regenerates final tasks and schedule deterministically; do not run it during an experiment.

## Layout
- `engine.py`: symbolic ANF arithmetic, incremental elimination, proof checker, exact reverse-row feature search, grammar and prior.
- `v5.py`: raw token inference controller, model-free planners, direct full-dictionary solver, reproducible schedule and replay.
- `test_v5.py`: exact/concrete comparisons, grammar, corruption, adapter mock and V4 regression.
- `v4_goal_fix.py`, `v4_reference.py`, `v4_regression.json`: standalone corrected goal recognition/closure; original V4 is untouched.
- `analyse.py`: replay local model and planner results, verify certificates and manifest, compare matched controls, quantify masked probability mass.
- `RESEARCH_REPORT.md`, `CLAIM_LEDGER.tsv`: design, results, theorem scope and limitations.
