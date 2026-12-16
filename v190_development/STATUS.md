# V190 — frozen, paired comparative outcomes

**Experimental G1 branch; not a default promotion.** The 379 initial
runs cover 174 general tasks × two arms, 19 no-search-reuse ablation
runs, and 12 legacy construction compatibility tasks. All 116 tests
passed before and after source freeze; all source/input/harness/reference
file hashes passed.

| General cohort | V189 empty | V190 agenda |
|---|---:|---:|
| Inherited (164) | 155 | 160 |
| New post-source-freeze (10) | 4 | 8 |
| Total (174) | 159 (91.38%) | 168 (96.55%) |
| CPU seconds (sum) | 270.76 | 240.57 |
| Wall seconds (sum) | 272.83 | 242.64 |
| Paid work (sum) | 6,963,971 | 5,871,042 |
| Wrong certified answers | 0 | 0 |
| Replay errors | 0 | 0 |
| Process failures / watchdogs | 0 | 0 |

Net +9 checks (+5.17 percentage points), zero baseline-only cases,
11.15% lower sum CPU in the matched cold run. Cross-version paid units
are coarse and not precisely equivalent. Four concurrent subprocesses
and six-second internal limits permit wall-contention effects; compare
only the matched rerun, not raw times measured during earlier releases.

## Gains

| Cohort/ID | Exact result | New program |
|---|---:|---|
| regression_fresh/H2 | 18 | hyper_frontier |
| regression_fresh/S3 | 52 | hyper_frontier |
| v189_breadth/11 | 6564318 | lower, injective |
| v189_breadth/14 | 7 | multi_chart |
| v189_breadth/16 | 93 | hyper_frontier |
| v190_fresh/01 | true | logic, repeated finite fibre |
| v190_fresh/04 | 243 | hyper_frontier |
| v190_fresh/06 | 1635312 | lower, injective |
| v190_fresh/07 | 8 | multi_chart |

V190's new agenda certificates account for 147 of 168 checked
solutions; 21 use competing legacy producers. The explicit program-depth
histogram is 1:33, 2:86, 3:23, 4:5. This excludes structure internal
to primitive payloads. New partition instruction is tested with
replay and tamper cases, but appears in none of the accepted primary
certificates. Do not claim it improved this score.

Aggregate agenda instrumentation across 174 tasks:
5,893 proposed worklets; 2,265 started, 5,385 metered suspensions,
5,745 resumes (also after child results), 485 open holes,
406 checked solved non-root obligations; 23 reuse hits on solved
subproofs across 5 tasks, 22 shared-open-obligation requests on 22
tasks. These counts include work on unsuccessful or abandoned
alternatives, not just accepted proofs. Seven reviewed example
certificates and trace prefixes accompany the raw per-row scores.

## Ablation

The prespecified 19-case subset obtained 13/19 in both arms. With
search-obligation sharing enabled: 2,399,576 paid, 36.03 CPU seconds;
disabled: 2,416,239 paid, 38.97 CPU seconds. The modest paid saving and
single-run CPU difference are not evidence of a solve-rate benefit.
The no-reuse arm still retains checker memoization. There was no
cross-task training experiment.

## Remaining failures

Both V190 arms remain unresolved on the four inherited cases:
regression_exposed/C5 (15-element permutation), D5 (120-vertex
forbidden distances), regression_fresh/C4 (14-element permutation),
D3 (128-vertex forbidden distances). The fresh triple-and-pair
weighted subset (05) reaches the paid cap; the unequal-Hessian
convex intersection (08) exhausts supported agenda candidates.
No unjustified answer is returned. Separate post-primary budget
probe below is descriptive and does not enter the frozen results.

Legacy construction compatibility: 9/12 verified, same existing route
as V189; not a new V190 design comparison. The inherited suite was
used during development. The 10 new tasks were authored after source
freeze, but by the same researcher, not independently blind.
The checker validates a supplied program without rerunning the
agenda, but shares trusted lowering/arithmetic and recurrence kernels.
V190 searches combinations of supplied inference laws, not arbitrary
new laws. No promotion claim beyond measured coverage.

Source freeze: ae846b295c391b863b4cef527585cdab1aa15b78.
Input freeze: 11234e327294f6492088432e05e00a81d8f9b2cd.

Raw subprocess logs are not included in the Git delta; per-row
outcomes, exact references/methods, aggregates, reviewed certificates
and trace prefixes, reproduction harness and manifests are published.

## Post-primary cap-only probe

For the four inherited unresolved cases, a separate sequential cold run
raised the cap from 300,000 to 1,200,000 while retaining the six-second
internal wall limit. No source changes. Independently replayed results:

| Case | Result at 4× cap | Paid / termination |
|---|---|---|
| regression_exposed/C5 | unresolved | 1,200,000 / paid cap |
| regression_exposed/D5 | unresolved | 963,677 / wall deadline |
| regression_fresh/C4 | 99,133,496 verified | 1,064,461 / success |
| regression_fresh/D3 | unresolved | 1,172,124 / wall deadline |

The 14-element permutation is demonstrably budget-limited at the
standard cap; increasing only the nominal work allowance sufficed.
Two graph cases become wall-limited, not proven unsolvable. The
15-element permutation still exhausts the larger cap. This is a
post hoc diagnostic, not a change to the reported 168/174 primary
score. See budget_probe.json and audit/probe_budget.py.
