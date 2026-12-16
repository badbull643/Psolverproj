# V202 reproduction
Python 3.12.16, greenlet 3.5.5, numpy 2.3.5, SymPy 1.14.0, SciPy 1.17.0. After extracting complete archive:
```sh
cd v202_development
sha256sum -c source_frozen.sha256 harness_frozen.sha256 library_frozen.sha256 development_fixtures.sha256 inputs_frozen.sha256 results_frozen.sha256
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. python -m unittest discover -s tests
git bundle verify local_freeze.bundle # in a Git repository
```
Use a throwaway extraction; rename results_v202 before rerunning. Source and acquisition record before fresh input creation; see local bundle and commit IDs. User authorised complete publication on a new branch after evaluation. Parent V201 exact archive separately available in ancestor branch.
```sh
mv results_v202 results_v202_original
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. python audit/run_v202.py > rerun.log
PYTHONPATH=. python audit/reference_v202.py > rerun_reference.log
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. python audit/score_v202.py > rerun_score.log
```
The runner explicitly removes V201 support_engine.py and support_program.py from every V202 worker, copies only one input and fixed libraries. Acquisition from exposed V191/09 is recorded: audit/acquire_v202.py reconstructs the library from checked proof, no fresh literals. Cold constructor arm has no plan library, reuse-only has the acquired plan and disallows enumeration. Removed mode has no replacement route. Independent scoring verifies exact certificate against original input and compares reference; shared semantic primitives, not a second independent formal verifier. Same-author targeted fresh controls, not a blind test. Native symbolic/numeric accounting approximate, CPU time varies. No external network or intervention during primary.
