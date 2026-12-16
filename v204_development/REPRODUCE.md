# V204 reproducibility
Extract full checkpoint; enter v204_development. Python 3.12, greenlet, numpy, sympy, scipy. One literal per process, separate temp copy, 2GiB AS, standard 6s internal/10s watchdog and inherited paid caps (300k usual). All new solver runs have physically deleted old native dispatcher and recursion modules; each process JSON records exact deletion hashes. Independent scorer recomputes deletion manifest and verifies final certificates using unchanged V203 verifier, matching independent references and exact ledger.
```sh
sha256sum -c source_frozen.sha256 harness_frozen.sha256 inputs_frozen.sha256 library_frozen.sha256 results_frozen.sha256
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. python -m unittest discover -s tests
git bundle verify local_freeze.bundle # within a git repository
```
For rerun in disposable extraction, move original results first:
```sh
mv results_v204 results_v204_original
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=.:audit python audit/run_v204.py > rerun.log
python audit/reference_v204.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=.:audit python audit/score_v204.py > rerun_score.log
```
Source/scoring freeze before fresh authoring; fresh literal and independent reference program separately input-frozen. Reference outputs generated only after all workers complete. Same-author targeted exposure not independent blind/G2. Source and input frozen commit IDs and bundle retained. Do not run reruns over original records.
