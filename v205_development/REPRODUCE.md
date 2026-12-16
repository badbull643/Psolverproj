# V205 reproduction
Extract checkpoint, enter v205_development. Python 3.12, greenlet, numpy, scipy, sympy. Usual paid cap 300k, inherited smaller caps, internal 6s, watchdog 10s, 2GiB and 4 cold concurrent workers.
```sh
sha256sum -c source_frozen.sha256 harness_frozen.sha256 library_frozen.sha256 acquisition_frozen.sha256 inputs_frozen.sha256 results_frozen.sha256
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. python -m unittest discover -s tests
git bundle verify local_freeze.bundle # in a repository
```
To regenerate lean source in disposable copy: python audit/build_lean.py. Teacher acquisition in disposable copy: move diagnostics_v205/teacher to another name, then run PYTHONPATH=. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit/observe_v205.py; then same environment python audit/induce_v205.py. Compare frozen library/hash; numerical proposal/scheduling resource variability possible. Acquisition originally only 10 exposed cases. Teacher records and independently checked source proof episodes preserved, learned library generated before fresh literals. To rerun benchmark in separate extraction:
```sh
mv results_v205 results_v205_original
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=.:audit python audit/run_v205.py > rerun.log
python audit/reference_v205.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=.:audit python audit/score_v205.py > rerun_score.log
```
All V205 learned/primitive-only/empty workers physically contain exact 17-file lean source and only input + mode-specific acquired capability file before process start. Original V204 code/library only baseline and independent checker. Same-author targeted new cases, not independent blind. Source+acquisition freeze, input/reference program freeze, evaluation unchanged. No automatic merge.
