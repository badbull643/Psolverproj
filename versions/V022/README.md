# V22 anchored mathematical representation discovery checkpoint
Python 3.13 / SymPy 1.14.0; CPU only. Read CONTINUE_FROM_V22.md, RESEARCH_STRATEGY_GUIDE.md and RESEARCH_REPORT.md. No model weights required for these diagnostics.

Reproduction from this directory:
```
sha256sum -c SHA256SUMS.txt
sha256sum -c PROTOCOL.sha256
sha256sum -c GEOMETRY_PROTOCOL.sha256
python freeze.py
sha256sum -c PROTOCOL.sha256
python experiment.py
python audit.py
python geometry.py
python geometry_audit.py
```
Re-running overwrites result JSON with new timings; copy archive first if original hash preservation desired. Exact outputs except timings and order of internal unordered sets should agree; `audit.py` and `geometry_audit.py` verify recorded certificates. Reference labels inherited from V21. Group and geometry examples nonblind and controlled. Full continuation archive contains V21 bundle unchanged. All prior negative results and open conjectures retained.
