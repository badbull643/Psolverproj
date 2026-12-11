# Directed reasoning-schema checkpoint

Additive O20–O24 continuation of Integer Discovery (O16–O19). Read RESEARCH_REPORT.md for exact statements, proofs, scope, citations and caveats. `directed.py` is the new exact-arithmetic engine; `lattice.py` is copied unchanged from prior checkpoint. Reproduce with `OPENBLAS_NUM_THREADS=1 python test_directed.py` (Python 3, SymPy 1.14, SciPy 1.17, NumPy). `results.json` and `run.log` are saved outputs. Verify with `sha256sum -c SHA256SUMS.txt`. No model experiment was performed. UNKNOWN is not nonreachability.
