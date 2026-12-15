# V174 — Cross-domain generality audit (development, G1 solver-only)

**Disposition:** genuine breadth on basic problems, sharply limited hard-problem success, and a major integration gap. Do not promote a new solver. Prioritise checked general-entry-point dispatch and evidence selection before more isolated conditional-controller optimisation.

Parent V173: `2558d39306154b671d43d1ed93d5064c2bcbac80`. Prospective protocol and unchanged engine frozen at `23894bb268a69c1e149cc3ed9d450e51c63d466e` before statements authored. All 48 literal statements/encodings frozen at `e0c27a529d4aa2799ccb5fda688f925728cbce60` before any solver execution; 210 Git object identities verified against that commit. Numeric references authored/computed only after all measured outputs were complete and checksummed. No engine edits, reruns for failed cases or modified encodings in the experiment.

## Scope and attribution

G1 solver-only audit under Charter §2b. Assistant authored 48 fresh synthetic statements across eight domains (two per intended easy/medium/hard tier); then literal readable V105 terms with statement parameters, no answer, feature, reduction, search hint or opaque predicate. All 48 parsed. Parser admission is not semantic coverage or solution success; continuous real domains are included even though the evaluator may not enumerate them. Difficulty is intended scale/structure, not empirically calibrated, and no external published-hard benchmark or blinded selection is claimed. Same author selected and translated cases; V174 is a development generality audit rather than blinded held-out external challenge. Human approved test plan and full archive publication. Engine alone produced run outputs; assistant subsequently authored independent reference computations, scoring and analysis. Cross-case persistent library disabled (fresh per-run libraries), so no demonstration of learned cross-domain reuse. Numeric constants describing problem objects/conditions named; zero-based indexing and unit offsets are syntax, not derived information. No Qwen/Ollama executable; no G2 claim.

General CLI `psolve.run` plus imported core is identical for V171–V173: V172 and V173 only add opt-in controller modules, not dispatch from that CLI. Thus 144 executions across the three snapshots are repeated independent measurements of the same entry point, not three distinct general algorithms. 6 seconds engine-requested wall budget; 12 seconds external process group cap, four concurrent jobs, one numerical library thread, fresh library and fixed seed. Measured CPU includes reaped child CPU where available, not a matched hard CPU cap; sum CPU and wall can differ due child processes. OR-Tools unavailable; no dependency installation or workaround mid-run. Native descriptor attempted on all 48 inputs; existing V139 projection, complete <=600000 ordered assignments and <=128 ground, only cardinality maximum. 30 opt-in controller runs on 10 admitted cases. Separate lane caps 192k inherited work/3000 search/131072 tables, 30s external per-case lane; projection and replay overhead separately reported. Native lane not directly comparable to wall-timed general CLI.

## General CLI answers

48 independent post-run reference values obtained using independent enumeration, algebraic roots/derivative, dynamic programming, modular arithmetic, combinatorial formulas, constructive bounds and HiGHS ILP (optimal termination plus checked witness and matching objective bound for ILP cases; not proof-assistant certificates). Strict exact agreement: integer/rational/Boolean exact, algebraic answer must match exact reference string; nearby approximation not credited. General engine evidence strength is a label, not an independent proof certificate. No-answer, crash and incorrect all count in denominator. For a search objective the value may represent a useful incumbent, not a logically false feasibility claim; it is scored as incomplete versus requested optimum. No false claim that all incorrect values are false certificates.

| Snapshot | Correct | Incorrect | No answer | Crash | Sum CPU (s) | Sum wall (s) |
|---|---:|---:|---:|---:|---:|---:|
| V171 | 28 | 11 | 8 | 1 | 216.38 | 162.09 |
| V172 | 27 | 11 | 9 | 1 | 220.71 | 164.38 |
| V173 | 28 | 11 | 8 | 1 | 220.30 | 164.30 |

Timing-related task completion difference L4 (correct V171/V173, abstain V172) under shared code; no version improvement claim. All 16 easy correct in all three. V173 exact-answer agreement 28/48 (58.3%), 24 labelled exhaustive, 1 exact-structure, 3 search. Wrong values: 10 search, 1 pattern. Eight abstentions and one crash on C4 (StopIteration in final candidate selection, same in all snapshots). No external process timeouts.

| Domain | Easy correct /2 | Medium correct /2 | Hard correct /2 | V173 /6 |
|---|---:|---:|---:|---:|
| Number theory | 2 | 2 | 1 | 5 |
| Algebra | 2 | 2 | 0 | 4 |
| Combinatorics | 2 | 0 | 0 | 2 |
| Geometry | 2 | 2 | 0 | 4 |
| Graph theory | 2 | 0 | 1 | 3 |
| Logic/constraints | 2 | 2 | 0 | 4 |
| Scheduling/resources | 2 | 1 | 0 | 3 |
| Discrete optimisation | 2 | 1 | 0 | 3 |

Overall totals 16/16 easy, 10/16 medium, 2/16 hard. The machine-readable summary is authoritative; no pooled numeric gap across unlike domains.

Selected outcomes:
- N5 50 million integers, answer 2,597,402 via engine-labelled exact structure: independently checked by periodic residue counts. N6 10 billion possible ordered pairs, answer 8,070,109, no answer from general route.
- A5 true real minimum -12, reported -11.999963785146186 (search), not exact; A6 5 real roots, abstains. G5 true maximum 5 sqrt(2), reported 7 from grid stabilization pattern: stable mesh values do not certify a continuous optimum. L6 true universal implication, abstains.
- C3 (24-bit no adjacent ones) 121393 and C5 (15-permutation adjacency) 19521035238, both abstain; L5 count 9259217 and S6 count 148994166750 abstain. These suggest counting state/factorization and exact real reasoning are missing or not dispatched affordably.
- D3 knapsack optimum 129 vs 112 search, D6 401 vs 333; no exact general closure. D4 6 matches via search, not an optimality certificate. H6 9 matches via search while native proofs leave wide gap; matching an answer is weaker than certification.
- V173 libraries record 105 'name', 37 'trace', 20 'certificate', 45 'schedule', 45 'ops', 13 level-1, 7 witness-link and 4 profile records (plus one unlabelled) summed across runs. These are records, not counts of verified novel operations; no cross-case reuse claim.

## Existing proof controller path

All 48 attempted without manual dispatch or alternate encoding. 10 admitted (20.83%): C4,C6,H1,H3,H5,H6,S4,S5,D4,D5. 38 not admitted: 30 not maximum, 3 not cardinality objective, 2 not explicit subset domain, 2 unsupported exponentiation (G4/G6), 1 no universal subset chain. The last is a sum-capacity predicate, not a universal subset predicate. No new grammar or rewriting allowed during experiment. All 30 returned valid checked intervals containing reference optimum and original-literal witnesses; all ten projections complete and checked. No conditional routes got admitted on these non-planted graphs, so the incremental acquisition itself is not exercised by these cases. V173's bounded-discovery changes reduce wasted work relative to V172.

| Case | Reference | V171 interval | V172 interval | V173 interval | General V173 result |
|---|---:|---|---|---|---|
| C4 | 16 | [16,16] | [16,16] | [16,16] | crash |
| C6 | 28 | [28,37] | [28,37] | [28,37] | 25 |
| H1 | 4 | [4,4] | [4,4] | [4,4] | 4 |
| H3 | 18 | [18,18] | [18,18] | [18,18] | 16 |
| H5 | 45 | [45,45] | [45,45] | [45,45] | 42 |
| H6 | 9 | [9,39] | [9,45] | [9,39] | 9 |
| S4 | 10 | [10,13] | [10,13] | [10,13] | 9 |
| S5 | 48 | [48,48] | [48,48] | [48,48] | 38 |
| D4 | 6 | [6,6] | [6,6] | [6,6] | 6 |
| D5 | 50 | [47,57] | [47,58] | [47,57] | 41 |

| Native metric (10 matched) | V171 | V172 | V173 |
|---|---:|---:|---:|
| Exact closures | 6 | 6 | 6 |
| Gap sum (same cardinality units) | 52 | 59 | 52 |
| Charged work | 815524 | 889421 | 827643 |
| Measured controller CPU s | 4.333 | 4.149 | 3.433 |
| Ref-containing intervals | 10 | 10 | 10 |

V173 vs V172 work -6.95%, CPU -17.26%, gap -11.86%, same exact closures. V173 vs V171 gap/exact equal, charged work +1.49%, CPU -20.77% (short runs and scheduler noise); no evidence of superiority in exact closure on these cases. All four partial native certificates useful in that verified feasible lower and global upper are returned; three lower bounds equal reference but optimum not proved by engine. D5 leaves [47,57] containing exact 50. H6's neatly defined residue cliques imply exact 9 in reference, but engine upper 39—a target for general construction of structural bounds.

Four cases general V173 missed but native V173 proved exactly: C4, H3, H5, S5. A retrospective union would yield 32/48 correct value agreements (general 28 plus four additional), not an achieved score of an integrated algorithm, not same total CPU/work, and not evidence that it will achieve 32 under a fixed shared budget. The value of the native controller is demonstrable; routing it into the general core is not implemented.

## Next checkpoint recommendation

V175: an audited general route admission/evidence arbitration layer. Use existing checked projection automatically from the unmodified literal term, budget for descriptor/projection/replay, choose between checked native evidence and existing general route based on observable eligibility and costs; do not use reference answers or domain labels for dispatch. All answers carry status (proved exact, certified interval, witnessed incumbent, tentative pattern or no result); no grid stabilization or approximate numerical value passed off as an exact answer. Fix shared candidate-identity exception between versions. Extend existing projection only with independently checked, bounded integer exponentiation if mathematically justified. Then evaluate count/constraint state factorization and exact real algebraic methods as generic named operations; not many per-domain patches. Compare integrated engine vs old general CLI and isolated controls on a *new* similarly broad fresh suite, equal end-to-end CPU/work/time where feasible. Keep exposed V174 as regression, not fresh evaluation. Separate subsequent sequential library-transfer test (freeze library-training corpus and holdout; compare blank vs learned library) and G2 Qwen when available.

## NOT IMPLEMENTED / limitations

No new engine operation introduced; no integrated dispatch or automatic reuse across different problems, no cross-domain learned-operation comparison, no automatic literal translation/weak reasoner, no Qwen G2 or blind published benchmark, no formal proof-assistant certification of all general outputs, no new exact real/weighted/count proof backend, no equal hard end-to-end CPU budget, no full historical repository verifier, no general complexity or scaling guarantee. Six-second development budget and curated synthetic statements limit inference. Full raw archive preserved; no merges or default promotion.

Persisted certificate audit: all 10 saved native projections rechecked against the frozen literal terms, all 30 saved certificates independently replayed from disk and all literal witnesses revalidated. All 1047 measured files rehashed unchanged; all 48 references obtained. See replay_summary.json, measured.sha256 and complete raw archive.
