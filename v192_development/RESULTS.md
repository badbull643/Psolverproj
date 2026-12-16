# V192 results: the B object nucleus
Four cold workers; same per-task work cap (mostly 300,000), 6 s internal, 10 s external; 2 GiB subprocess limit. 428 isolated runs, all completed without watchdog/exit failure. 129 unit tests pass. Source, harness, training, library and input SHA checks passed after execution. Independent reference comparison and fresh proof replay were performed only after the primary run. See PROTOCOL and THEORY for boundaries.

| Cohort | V191 baseline | B empty | B learned |
|---|---:|---:|---:|
| Existing evaluation (exposed) | 179/184 | not run | 179/184 |
| Construction (compatibility) | 9/12 | not run | 9/12 |
| New evaluation (same author, targeted) | 8/12 | 12/12 | 12/12 |
| Total matched | 196/208 | — | 200/208 |

No matched evaluation regressions, zero incorrect certified claims and zero replay errors across all arms. Ten of 12 new inputs were proved with the native B graph, two via V191 compatibility; the existing 184 were all handled by compatibility. Four improvements were fresh cases 04, 05, 06, 12 (baseline 300,000 paid and unresolved). Fresh aggregate work: 1,202,782 baseline, 85,146 empty, 93,273 learned. Fresh aggregate CPU: 8.692, 2.357, 2.407 s respectively. Existing regression aggregate work rose from 6,029,288 to 6,210,865 (+3.0%); native capability did not apply there. Both B arms solved all new cases; loaded definitions were invoked 19 times, 17 newly named vs 38 empty. Import/replay overhead means learned arm paid 9.5% more on this set than empty. These results are not evidence of generalization across all mathematical domains; targeted fresh cases are same-author. The gained capability is verified symbolic discrete integration and compositional proof construction, not a fully endogenous scheduler. The B object checker explicitly separates representability from proved truth. Native tasks/operations/proofs are B; legacy internals remain an adapter. Construction verification retains its existing finite checker, with incomplete host metering.

## Reproduction
From repository root, run `python v192_development/bootstrap.py` after materializing inherited V187–V191 source directories (see their archives). Then from v192_development:
```sh
sha256sum -c source_frozen.sha256
sha256sum -c harness_frozen.sha256
sha256sum -c library_frozen.sha256
sha256sum -c inputs_frozen.sha256
PYTHONPATH=. python -m unittest discover -s tests
# In a clean copy without results/:
PYTHONPATH=. python audit/run.py
PYTHONPATH=. python audit/reference_fresh.py
PYTHONPATH=. python audit/score.py
```
For the published exact run, extract primary_evidence.tar.xz into v192_development; it contains original answer/certificate, process metrics, stdout/stderr and replay records for all 428 executions. All results are frozen by results_frozen.sha256.
