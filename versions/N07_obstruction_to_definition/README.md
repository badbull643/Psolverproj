# Obstruction-to-definition checkpoint
Read RESEARCH_REPORT.md first. The earlier quantitative T1-T33 branch is preserved unchanged; this O1-O6 branch starts the obstruction-to-definition investigation.

Reproduce with Python 3.10+ from this directory (standard library only):

```
python run_tests.py
python transfer.py
python compare.py
```

Results are written to JSON. The included logs are actual runs; times vary. Test generators and expected mathematical properties are in source. The solver receives only rule descriptions, states and a degree bound. No external model or Lean runs were made. The checkpoint is exploratory and does not establish novelty or weak-model capability gains.
