# V20 executable checkpoint
Read CONTINUE_FROM_V20.md, unchanged RESEARCH_STRATEGY_GUIDE.md and RESEARCH_REPORT.md. Python 3, SymPy, SciPy, mpmath. Run from this directory:
```
sha256sum -c SHA256SUMS.txt
python experiment.py
python audit.py
python extended_collision.py
```
The scripts overwrite result files; keep an untouched extracted copy for integrity checks. Times are environment-dependent. `protocol.json` and first-attempt files have pre-run hashes. `extended_collision.py` is a post-primary exploratory check. All results, limitations and exact mathematical derivations in report. No model weights included. Complete continuation archive contains previous V19 bundle unchanged and this checkpoint.
