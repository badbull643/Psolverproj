# Reproduce V201
Use complete v201_development archive in a disposable extraction. Python 3.12.16, greenlet 3.5.5, SymPy 1.14.0, SciPy 1.17.0, numpy 2.3.5. All run source and data are included; no network access required to execute.
```sh
cd v201_development
sha256sum -c source_frozen.sha256 harness_frozen.sha256 library_frozen.sha256 development_fixtures.sha256 inputs_frozen.sha256 results_frozen.sha256
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. python -m unittest discover -s tests
git bundle verify local_freeze.bundle # from any Git repository
```
Portable Git history: git clone local_freeze.bundle to a fresh local directory, inspect source and input commit IDs from *_local_freeze_commit.txt. Initial fixture-copy issue and prefreeze trials preserved. Exact original acquired archive SHA in ARCHIVE_REINTEGRATION.
To rerun, preserve original output first (e.g. mv results_v201 results_v201_original), then:
```sh
PYTHONPATH=. python audit/run_v201.py > rerun.log
PYTHONPATH=. python audit/reference_v201.py > rerun_reference.log
PYTHONPATH=. python audit/score_v201.py > rerun_score.log
```
No reference execution, intervention or retuning during worker runs. Fresh inputs are post-source-freeze, same author, targeted plus controls. Continuous rational transfer cases deliberately constructed from mathematical families with known exact supports, so not independent blind evidence. Numeric proposal and scipy/sympy costs are coarse; compare cold CPU as well. CPU timing and deadline outcomes vary. Primary vs secondary and extended budgets separate.
