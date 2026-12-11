# Shape of a Problem — Representation V8

Offline cross-domain research. No GPU, no new local Qwen run. Start with `RESEARCH_REPORT.md` and `CONTINUE_FROM_V8.md`.

Reproduce (Python 3.12 or recent Python 3):

```
python benchmark.py
python stronger.py
python count.py
python verify.py
python verify_count.py
```

Only the independent verification scripts require SymPy; the solvers use the standard library. Do not rerun `freeze.py`/`freeze_count.py` for ordinary replay; frozen protocols and their SHA-256 fingerprints are included. Timing values will vary. All caps are unknown, not impossibility. `SHA256SUMS.txt` covers original stored files (re-running scripts overwrites the result files). The separate continuation bundle preserves prior archives and raw logs; the original N176 archive should be supplied separately to a new chat.
