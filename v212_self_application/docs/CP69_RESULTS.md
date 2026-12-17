# CP69 — paid adaptive search and callable-method induction

## Changes
The new standalone adaptive_collection module extends CP68 without modifying its source. It shares memoized exact vector operations and scalar-program evaluations across projection search, including undefined results; uses observation-vector aliases, prefers varying features before constants, and schedules prior rebinding, relation expansion, generic vector closure and higher-order method synthesis on a paid frontier. Each inherited transformer gets its own fair rebinding frontier. Actual root certification credits the winning top-level lane and the participating transformer/method; wrong root candidates accrue a failure. Top-level allocation uses normalized historical proof-winning frequencies, rather than unbounded inherited observation-fit credit. The inner lane weights are supplied heuristic scheduling choices (known-method and no-method regimes); they are not self-discovered or hard discovery-depth caps. Search cost is metered exactly as before; per-method utility cost captures the root-check cost rather than attributing the entire causal search effort.

New MethodBank adapts the existing generic target-vector join search to real callable values, including captured closure functions. It can synthesize programs from function application, numeric arguments, anchors, approved arithmetic, and prior named calls, even when there are no previous solving methods. Fits and held-out confirmations, plus non-memoized execution on the original projected callable, precede naming. The root must still pass the unchanged exact proof checker. No algebra-specific inverse or cancellation templates are added.

## Fresh cumulative comparison
All main arms inherit exactly the same audited CP68 training book. CP69 also initializes its top-level scheduling weights from the CP68 training root-winning lane counts (5 collection, 2 relational, 1 forward). Source, prior, history, runner and generator were hashed before the fresh random draw. The 12 training problems, 18 positive evaluation problems and two negative controls are developer-authored synthetic families, not independently authored external problems. Test records are isolated clones with no learning between them.

| Solver | Train /12 | 45k /18 | 500k /18 |
|---|---:|---:|---:|
| CP68 seed-only | — | 7 | 12 |
| CP68 experienced | 8 | 7 | 12 |
| CP69 seed-only | — | 10 | 15 |
| CP69 experienced | 11 | 15 | 16 |

CP69 trained at 782,765 paid units vs 2,336,789 for CP68 (66.5% less) and solved 3 more train problems. For the 12 overlapping high-budget trained successes, CP69 paid 407,449 vs CP68's 802,090 (49.2% less). CP69 retained every CP68 trained success at both budgets. CP69 experienced main arm gained 5 tight-budget successes vs CP69 seed-only and 1 high-budget success. At high budget only both hard-rational positives remained bounded. There were no false certificates.

Three collection transformers entered the CP69 main training book, of which two directly invoke the CP68 inherited multiplication transformer. Their learned scalar expressions are:
- prior difference projection on two incident ports;
- prior multiplication projection over args 0,1,2, then divide by arg 0;
- prior multiplication projection over args 0,1,2, then divide by arg 1.
The latter recursively composed transformer transferred on all three fresh distinct-denominator equations at 13,381, 13,382 and 13,596 paid units (all bounded in trained CP68 at 500k). The other recursively composed transformer transferred to a double-wrapped relation at 34,996 units. Their original exact root proofs replayed. This is fresh evidence of recursive transformer acquisition and reuse, not just pre-specified multi-step algebra.

No new collection solving method entered the main training book: the prior CP67 method sufficed for its successes. The independent method-isolation experiment tests the new mechanism rather than claiming that main gains came from it.

## Method isolation
Remove every CP67 higher-order method and start with no new CP69 method, keeping CP68's graph projection and collection knowledge. Run only the collection lane. Four fresh training tasks (two translations/reflections, two reciprocals), followed by six positive tests from the same two families and one negative control. New method synthesis is enabled in all three test modes, including the ablation, which removes just the learned method definitions from the trained book while retaining newly acquired transformers.

| Mode | 12k /6 | 100k /6 |
|---|---:|---:|
| No new training | 3 | 3 |
| Experienced | 6 | 6 |
| Newly learned methods removed | 3 | 3 |

The training arm certified 4/4, acquiring the callable-consuming program (invoke (arg 0) (arg 1)) from a reflected-affine projected callable F(x)=99-x. The program maps (F,y) to F(y); it is an inverse only in applicable circumstances, not an asserted universal rule. It independently transfers to all six fresh positives, including three structurally different reciprocal problems. Without it, the three translations can acquire a different method y-F(anchor) locally, but the reciprocal cases remain bounded. All six experienced positives were certified under 5,700 paid units. This shows autonomous acquisition and reuse of a new higher-order method with no inherited solver method available in the isolated lane, though prior structural representations remain available.

## Verification and limitations
5/5 development controls passed. Both candidate and comparator result files reproduced byte-for-byte. Audit checks source and training lineage, independent Fraction enumeration, observation rows, definition hashes/dependencies, counterfactual invariants, non-memoized callable execution, fit/confirmation, proof utility provenance, and all 141 root proofs across the arms, with zero false certification. 13 new method-definition events across isolated forks are two distinct newly acquired method program forms, not 13 distinct learned shared methods.

Equality incidence extraction and empirical diagonal-invariance tests remain supplied; sampled aliases can suppress useful off-sample alternatives. The grammar and search allocation policy, including inner weights and the candidate fit/confirmation criteria, are engineer-designed. Method isolation deliberately covers two simple synthetic families and leaves the CP68 structural book present. The fresh main experiment shows broad gains over its limited synthetic mix, not unrestricted structural discovery or universal algebraic equivalence. Negative bounds are not impossibility proofs. No full legacy regression, external benchmark, Qwen run, or production integration, and no remote repository update.

Next: use the closed loop of learned transformations and learned solving methods to propose other callable representations and even new applicability tests. Expand the structural representation beyond root equality and single-variable scalar callables, starting with genuinely coupled constraints and multi-port hypergraph functions. Make search-policy selection itself learn from proof utility and search opportunity cost rather than fixed designer weights.
