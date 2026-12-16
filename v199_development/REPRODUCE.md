# Reproduce V199
From a clean extraction of v199_development (all sources, libraries, frozen cases and records included; no Git access needed):
```sh
sha256sum -c source_frozen.sha256 harness_frozen.sha256 library_frozen.sha256 inputs_frozen.sha256 results_frozen.sha256
PYTHONPATH=. python -m unittest discover -s tests
```
To rerun all cold workers in a disposable extraction:
```sh
mv results_v199 results_v199_original
PYTHONPATH=. python audit/run_v199.py > rerun.log
# Independent oracle only once all workers complete
PYTHONPATH=. python audit/reference_v199.py
PYTHONPATH=. python audit/score_v199.py > rerun_score.log
```
Python 3, greenlet dependency (as in inherited V191); all reference values computed outside workers. Worker switches and exact limits in PROTOCOL.md. Output includes command, wall, CPU, RSS, exit, watchdog, all recorded B evidence and paid ledger, certificate or unresolved reason (or stderr if process failure), and independent replay result. Runtime/deadline variability can affect capped search. New mathematical rule is supplied and checker reconstructs tree; unknown or out-of-scope results must remain unresolved. 
