# V187 — Symbolic carrier construction: measured result

G1 only. Candidate research engine, not default promotion.

## Primary benchmark

132 general tasks (116 inherited plus 16 newly authored after the initial source freeze), three V187 modes. Exact, independently reference-correct and replay-checked:

| Mode | Inherited 116 | Fresh 16 | Overall 132 |
|---|---:|---:|---:|
| V187 plain lazy | 85 | 10 | 95 |
| V187 generated carriers, empty catalogue | 91 | 14 | 105 |
| V187 generated carriers, learned catalogue | 91 | 14 | 105 |
| V185 historical control / rerun on fresh | 90 | 6 | 96 |
| V186 historical control / rerun on fresh | 55 | 1 | 56 |

V185 reference-correct even without replay: 95/116 inherited and 7/16 fresh (102/132). Old inherited results are frozen historical runs, not simultaneous reruns. Fresh controls were run on the same inputs. Nominal paid limits are not equivalent across kernels; comparison is not an equal-work proof. All V187 primary arms reported zero incorrect exact claims and zero replay errors; replay shares the kernel and is not an independently implemented verifier. Reference evaluation is separate. Compatibility synthesis: 9/12 reference-correct and replay-checked, separate from general results.

V187 symbolic cohort 8/8 vs plain 4/8, V185 3/8 checked, V186 0/8. Broader fresh cohort 6/8 vs V185 3/8 checked (4 correct), V186 1/8. Learned 3 programs from 48 exposed inputs (36 verified), invoked 18 times across 14 primary tasks, but no incremental coverage over empty catalogue. Aggregate paid units: plain 7,607,636; project 6,469,978; learned 6,470,022. This aggregate mixes successful/unsuccessful jobs and is not an isolated speed test.

Budget diagnosis: 23 learned paid-cap failures received 4x nominal paid cap, same wall policy. Two more verified (N6 and fresh breadth 10); remaining 21 still exhausted paid cap. Four other primary failures were outside this cap diagnostic (unsupported/lowering or other causes). This is evidence that increasing this particular cap alone did not resolve most failures, not proof that compute is irrelevant.

## Audit

440 primary rows including controls and design compatibility. Initial primary was preserved locally unscored and superseded after fixing a typed nested boolean/integer cache identity bug; correction, retraining and repeated primary were frozen before scoring. Three templates exactly reproduced. 88 tests passed after correction; manifests verified. See CORRECTION.md and PROTOCOL.md. Fresh cases are researcher-authored and not independently blind. Full raw run evidence remains local; published text includes source, input/reference data, per-row outcomes, aggregates, training catalogue and diagnostic summaries, not raw logs.

Remaining fixed structures: shared finite semantics, ring/CRT proof rules, interval laws, exact real sign-cell and box algorithms, budget charging policy and structural search heuristics. Non-polynomial/unbounded real reasoning, arbitrary algebraic extrema, general multivariate optimisation and many combinatorial tasks remain unresolved. No claim of unrestricted mathematical generality.
