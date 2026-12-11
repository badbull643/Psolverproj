# Shape of a Problem — Lazy Consequence V6

An **offline mathematical engine checkpoint**, not a new model run. No new packages, CUDA, GPU or model required. Python 3.10+ standard library only. Read RESEARCH_REPORT.md first. The N176 archive is referenced by exact internal source paths and hashes in archive_provenance.json; it is not duplicated here. The V5 model logs are included for the retrospective audits.

From the extracted directory, use your existing Python (the working D: environment is fine):

```powershell
& "D:\ShapeOfProblem\venv\Scripts\python.exe" benchmark.py
& "D:\ShapeOfProblem\venv\Scripts\python.exe" verify_v6.py
& "D:\ShapeOfProblem\venv\Scripts\python.exe" deferred_audit.py
& "D:\ShapeOfProblem\venv\Scripts\python.exe" seed_audit.py
& "D:\ShapeOfProblem\venv\Scripts\python.exe" proposal_audit.py
```

The scripts recreate the corresponding JSON files in the folder. Benchmark runs overwrite timing measurements; use a copy to preserve originals. Timings will differ by hardware. `verify_v6.py` requires `results.json` from the benchmark, which is already supplied. `freeze_v6.py` is the audit-only generator, not a prerequisite. The source protocol hash is checked by benchmark.py. Reference data is used to grade and verify, not to order search.

API: `from lazy import solve; solve(task,k=16,node_cap=5000,work_cap=2000000,seed=(),policy='deferred-goal')`. A seed is a set of mandatory support terms encoded as integer masks, NOT a pool of optional features. `separated` returns a globally checked polynomial separator; `excluded-within-bound` returns a complete bounded search DAG; `unknown` means a cap was reached. None of the latter statuses proves reachability. `small-row` is the original benchmark policy, `first-row` is its simple branching ablation, and `deferred-goal` is a post-benchmark improvement. An optional model ranking policy would need to be tested separately; it is not implemented as a GPU runner in this checkpoint.

No action required on your computer to advance the present result: all included experiments have already run. If independently reproducing, preserve the supplied logs and return the new JSON files only if desired.
