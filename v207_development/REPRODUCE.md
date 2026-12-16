# Reproduce V207
Requires verified V205 and V206 archives beside v207_development. Use their original parent archive manifests. V207 source and input local freeze commits are recorded in source_local_freeze_commit.txt and inputs_local_freeze_commit.txt; local git bundle preserves freeze ancestry. Source/library/protocol freeze before fresh literal authorship and reference script; both before primary. Archive publication is retrospective.
Check manifests:
```sh
sha256sum -c source_frozen.sha256 acquisition_frozen.sha256 inputs_frozen.sha256 results_frozen.sha256
PYTHONPATH=lean_source:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m unittest discover -s tests -v
```
In disposable copy, run archive_inventory and recover_traces under original V205 PYTHONPATH only; then move diagnostics/acquisition aside and run audit/acquire.py under lean_source. Preserve originals; initial exploratory acquisition is in diagnostics/acquisition_dev1. Use exact archived baseline source and library. In disposable copy move original results aside, run audit/run.py, execute cases/reference.py after primary, then PYTHONPATH=lean_source python audit/score.py. No old legacy inference inside either worker. Compare exact manifests; resource variation possible.
