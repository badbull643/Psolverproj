# Unified reasoning checkpoint (solver pilot; not N224)

Python 3 + SymPy 1.14. Read RESEARCH_REPORT.md for scope, results and limitations.
- `sha256sum -c SHA256SUMS.txt` verifies archive files.
- `python run_benchmark.py` replays the frozen solver benchmark and overwrites results.json; preserve original results before rerunning if comparing timings. Check benchmark.json against BENCHMARK.sha256. `freeze.py` is the reproducible source of the locked benchmark.
- `python feedback_pilot.py selftest` verifies the local typed proposal checkers.
- `python feedback_pilot.py preflight` checks for a local Ollama endpoint.
- On the machine with the approved Qwen model installed, `python feedback_pilot.py run` runs a separate six-control-task pilot (does not install models, does not execute generated code). Original N224 requires separate ISL tasks and contamination probe. No model inference has occurred.
- `results.json` includes every certificate and timing; `run.log` gives aggregates. Prior module files preserved.

This is a prototype for trusted, typed mathematical problem inputs. Not a secure service for arbitrary untrusted data, not a general mathematical problem solver. No model-driven Loop B or weak-model amplification result yet.
