# V203 reproduce
Python 3.12.16, greenlet 3.5.5, numpy 2.3.5, SymPy 1.14.0, SciPy 1.17.0. Entire frozen source, input, libraries, raw records, parent provenance and Git history included. Extract, enter v203_development:
```sh
sha256sum -c source_frozen.sha256 harness_frozen.sha256 library_frozen.sha256 development_fixtures.sha256 inputs_frozen.sha256 results_frozen.sha256
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. python -m unittest discover -s tests
git bundle verify local_freeze.bundle # in a git repository
```
Acquisition (pre-fresh, exposed source proofs only): PYTHONPATH=. python audit/acquire_v203.py reconstructs library from actual V197 cut code, exact replay and origin proof records. Preserve original before rerun in disposable extraction:
```sh
mv results_v203 results_v203_original
PYTHONPATH=. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit/run_v203.py > rerun.log
PYTHONPATH=. python audit/reference_v203.py > rerun_reference.log
PYTHONPATH=. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit/score_v203.py > rerun_score.log
```
V202 control deletes V201 modules, V203 workers delete V201 and V202 modules. Each solver sees one literal problem and fixed allowed libraries. Acquired square wrapper library copied only in mined-only test. Actual B proof graph recursively checked against original literal problem on fresh checker instance, which shares semantic primitive implementation. Coarse numeric/symbolic accounting and cold CPU reported. Source freeze before new cases, no primary intervention, same-author targeted transfer not independently blind.
