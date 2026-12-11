# Shape of a Problem — V7: ambiguity and representation

All offline experiments have already run. Python standard library only. The optional Qwen decision diagnostic reuses the V3–V5 llama-cpp-python 0.3.4 environment and exact GGUF fingerprint; no new installs.

## Optional local model diagnostic
Extract to its own folder, open PowerShell there, and quit Ollama. Run individually:

```powershell
& "D:\ShapeOfProblem\venv\Scripts\python.exe" rank.py selftest
& "D:\ShapeOfProblem\venv\Scripts\python.exe" rank.py run
```

26 scheduled probability queries (13 decisions, two candidate orders); three additional preflight evaluations. No model generation loop, no KV rollback. The runner resets context for each prompt. GPU not tested by the author. If locating the GGUF fails, pass `--model "full path to the same GGUF blob"`. Do not reinstall or change backend unless necessary. Resume with the same command in the same folder; manifest mismatch prevents mixing configurations. Send `v7_local_rankings.jsonl`, `v7_local_summary.json`, `v7_local_manifest.json`. `rank.py summary` recomputes summary from raw logits. This is an optional ranking diagnostic, not a claimed end-to-end speed test. The strongest symbolic lookahead already ranks all 13 correctly.

## Offline reproduction
`protocol.json` contains frozen generation seeds and grading constructions. `freeze.py` reproduces it. To reproduce primary results in a fresh copy, remove `results.json` (or move it aside), then `python benchmark.py`. It writes after each task and resumes. `initial_results.json` and `engine_initial.py` preserve the first run before the RREF inconsistency edge-case fix. All non-timing primary results were identical after the fix.

Run `python verify.py`, `python stronger.py`, `python sparse_basis.py`, `python audit.py` in that order after benchmarking. `stronger.py` may use substantial RAM (~1.36M half-supports). Run `python decisions.py` only to rebuild the offline decision protocol; it includes timing fields, so regenerating changes the protocol digest. Keep the provided frozen decision protocol for any actual model runs. `python rank.py selftest` does not require the model or llama_cpp. Do not rebuild protocol after model runs.

See RESEARCH_REPORT.md and CLAIM_LEDGER.tsv for limitations. All timings here are single container CPU runs, not user hardware. Neither the overall Shape conjecture nor LLM amplification is proved.
