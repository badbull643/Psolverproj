# Shape of a Problem — V19 executable research checkpoint
Start with CONTINUE_FROM_V19.md and unchanged RESEARCH_STRATEGY_GUIDE.md. RESEARCH_REPORT.md contains full theorems, limitations and results; CLAIM_LEDGER.tsv classifies claims. All cases are controlled diagnostics, not blind performance evidence.

Requirements: Python 3 and SymPy 1.14.0. From extracted directory:
```
sha256sum -c SHA256SUMS.txt
sha256sum -c PROTOCOL.sha256
sha256sum -c WEAK_PROTOCOL.sha256
python experiment.py
python weak.py
python audit.py
```
The scripts overwrite JSON raw result files, and measured time will differ. Keep a copy of original archive if comparing hashes. protocol.json is frozen original selection; WEAK_PROTOCOL.json is separately frozen exploratory follow-up. Raw original run/audit logs included. The continuation bundle includes this checkpoint and preserved V18 bundle. Historical manuscripts are carried forward. No GPU or internet needed for reproduction.
