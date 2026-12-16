# Reproduce V200
Extract v200_development and verify:
```sh
sha256sum -c source_frozen.sha256 harness_frozen.sha256 library_frozen.sha256 inputs_frozen.sha256 results_frozen.sha256
git bundle verify local_freeze.bundle # in a Git repository
PYTHONPATH=. python -m unittest discover -s tests
```
The local two-commit freeze history is portable: git clone local_freeze.bundle to a fresh directory, inspect both commit IDs in *_local_freeze_commit.txt. All frozen sources, cases, archives of prefreeze failed attempts, main and secondary outputs are included. Parent archive and source hashes documented. Rerun only in a disposable extraction:
```sh
mv results_v200 results_v200_original
PYTHONPATH=. python audit/run_v200.py > rerun.log
PYTHONPATH=. python audit/reference_v200.py
PYTHONPATH=. python audit/score_v200.py > rerun_score.log
```
Python 3.12.16, greenlet 3.5.5. Runner copies only source, literal problem, and fixed libraries into each cold process. Oracle and exact replay only after all primary/secondary arms. Work proxy not identical to CPU; runtime/deadline outcomes can vary. No intervention in an evaluated run. Both primary arms, targeted chain and matched extended cap explicitly separated in protocol and scorer.
