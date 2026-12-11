# V13 reproducible checkpoint

Read `CONTINUE_FROM_V13.md`, unchanged `RESEARCH_STRATEGY_GUIDE.md`, `RESEARCH_REPORT.md`, and `CLAIM_LEDGER.tsv`. `inherited/` contains the complete verified V12 standalone checkpoint, including inherited algorithms; do not modify it. The complete continuation bundle additionally nests the full V12 bundle. Original N176 full archive not supplied.

Python 3, CPU only. From extracted checkpoint directory (not inherited):

```
python -m pip install -r requirements.txt
# verify SHA256SUMS.txt before rerunning
python freeze.py
python polynomial.py
python graph.py
python audit.py
```

`freeze.py` regenerates the exact input protocol, then the two experiments write JSON and print logs. `audit.py` verifies results separately with exact arithmetic and complement-clique reference. To recreate logs redirect stdout to `polynomial.log`, `graph.log`, `audit.log`. Results contain all 3 repetitions. Timing will vary, and numerical LP choices may vary by version/platform. `SHA256SUMS.txt` records the delivered snapshot; rerunning changes measured result files. Python/SciPy/SymPy/NetworkX versions recorded. No inference model, GPU or external services needed. Human formalization not measured; no blind problem-solving claim.
