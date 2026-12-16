# V193 results: recursively checked B strategy construction
Four cold workers; same caps (mostly 300,000 paid), six seconds internal, ten seconds external and 2 GiB process limit. 464 isolated primary executions; all completed without watchdog/exit failure. 135 tests passed. Source/harness/training library/input hashes verified after primary. Fresh references computed only after primary. All certified outputs independently replayed and compared with reference; no incorrect certified claims or replay errors.

| Cohort | V192 learned | V193 empty | V193 learned |
|---|---:|---:|---:|
| Previous evaluations (exposed) | 191/196 | not run | 191/196 |
| Construction | 9/12 | not run | 9/12 |
| Fresh evaluation (same-author, targeted + controls) | 11/16 | 15/16 | 15/16 |
| Matched total | 211/224 | — | 215/224 |

Four matched gains (fresh 02, 03, 04, 05), all V192 failures paid 300,000. No matched regression. Fresh 15 (unrelated tuple/ellipse count) remains unresolved for every arm. Fresh 01–12 target new laws; V193 solves all with checked strategy graphs, while V192 solves 8. Fresh 13–16 are out-of-domain controls; both solve 3/4. Existing evaluation solves five via the new strategy engine, remaining via V192 native or inherited capabilities. No independent/blind holdout.

Fresh aggregate work: baseline 1,671,658; empty 516,568; learned 563,296. Fresh aggregate CPU 11.6271, 4.5696, 4.5750 s respectively (includes common unresolved case); learned vs baseline work -66.3%, CPU -60.7%. Existing evaluation work rises from 6,304,138 to 6,751,476 (+7.1%), CPU 87.2430 to 87.6325 s (+0.45%). Learning did not improve solve rate and cost 9.0% extra measured fresh work vs empty; it reduced expanded fresh states 130->124 and candidate edges 218->210. The learned arm used imported macro definitions six times on fresh tasks, once on regression; two contextual placements independently visible in fresh result programs, including nested guarded sum #04 and compound Boolean goal #06. Fresh learned programs contain 72 elementary steps across 12 proofs; longest is 15 steps on #07 universal residue coverage. Fresh #03 count union/point exclusion contains 13 steps. 12 newly named programs in fresh arm and five on regression. Macro names certify syntactic composition of guarded rules, not universal solving; every call verifies its guards and final proof anew.

These data support endogenous *composition of available semantic rules*, not invention of arbitrary primitives. No fixed problem-to-strategy recipes were coded: elementary rule implementations, the endpoint, search priority and one-third reservation remain host-defined. V192/V191 fallback is still present. The proof checker recomputes local rule semantics; independent references provide a separate check of those semantics. See THEORY and PROTOCOL.

## Reproduce
From repository root materialize V192 inherited files using its bootstrap and archive instructions, then run `python v193_development/bootstrap.py`. From v193_development:
```sh
sha256sum -c source_frozen.sha256
sha256sum -c harness_frozen.sha256
sha256sum -c library_frozen.sha256
sha256sum -c inputs_frozen.sha256
PYTHONPATH=. python -m unittest discover -s tests
# In a clean directory without results/:
PYTHONPATH=. python audit/run.py
PYTHONPATH=. python audit/reference_fresh.py
PYTHONPATH=. python audit/score.py
```
For exact published run, extract primary_evidence.tar.xz into v193_development: all 464 subprocess outputs, certificates, metrics, stdout/stderr and replay records. Compare results_frozen.sha256. Library and source are separately frozen.
