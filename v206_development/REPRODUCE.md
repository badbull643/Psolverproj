# Reproduce V206
Python 3.12, NumPy, SciPy, SymPy, greenlet; exact V205 parent extracted alongside v206_development as v205_development. Obtain V205 archive per root V205_ARCHIVE_INDEX.md, verify parent six manifests. Within V206:
```sh
sha256sum -c source_frozen.sha256 acquisition_frozen.sha256 inputs_frozen.sha256 results_frozen.sha256
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=lean_source python -m unittest discover -s tests -v
git bundle verify local_freeze.bundle # from repository
```
To reproduce offline acquisition in a disposable copy, move diagnostics/sources and the acquired/combined V206 libraries aside; run PYTHONPATH=lean_source OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit/acquire.py. Exact source proof and source provenance recorded. To rerun experiment in disposable copy, move results and primary.log aside, run python audit/run.py > primary.log, then python cases/reference.py, then PYTHONPATH=lean_source OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit/score.py > scoring.log. Do not replace original raw evidence. All workers isolated with exact inventory hashes and only problem.json and acquired.json. Timing/resource variations are possible.
