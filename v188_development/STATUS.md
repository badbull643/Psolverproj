# V188 measured result — proof-program synthesis

## Primary evaluation
All three general arms rerun on the same 148 literal inputs, same nominal
paid caps and 6s wall. 456 primary runs including 12 separate design
compatibility jobs. All values scored against independent reference data
and returned certificates replayed; 97 tests pass before and after.

| Arm | Inherited 132 | V188 fresh 16 | Verified /148 | Aggregate CPU s | Wrong exact claims |
|---|---:|---:|---:|---:|---:|
| V187 frozen catalogue | 105 | 4 | 109 | 143.038 | 0 |
| V188 empty new library | 123 | 11 | 134 | 123.642 | 0 |
| V188 learned new library | 122 | 11 | 133 | 116.820 | 0 |

Empty V188 is +25 checked solves, no losses relative to this rerun,
+16.89 percentage points overall. 13.56% lower aggregate CPU time.
Wall sums 144.539, 124.984, 118.323 seconds respectively (sum of
per-job measurements, not total elapsed experiment time). Paid sums
7,973,635, 6,723,459, 6,836,591; new instruction work units are coarse
and not identical across kernels. No process failures or replay errors.
Compatibility: 9/12 checked, separately reported.

## Mechanisms
89 verified empty-V188 answers used newly synthesized certificates:
45 residual-statistic recurrences, 26 preferred-cover proofs,
14 integer fibres, 4 quadratic identities. Remaining 45 used retained
V187 semantic paths. Of the 25 improvements: 15 cover, 5 fibre, 4
quadratic, 1 residual recurrence. The certification checker validates
the concrete proof (witness/cover/split tree or selected program and
exact execution); it shares trusted lowering and arithmetic, not a
fully independent formal verifier. References are separate.

Examples: inherited G6: 64 binary coordinates, 2^64 original
assignments. Constructed 32 pair-clique partition and an attaining
witness, one search state, 59,378 paid including replay. Exact optimum
32. Inherited G5 and fresh regression G4: algebraic optima 5*sqrt(2)
and 7*sqrt(13), respectively. Fresh V188 representation 01: exact
polynomial sum 2136752568371122332707540089125729.
Selected self-contained literal inputs and certificates are in examples/.

## Learning ablation
Train on all 48 exposed general inputs with empty new library; 43
verified training successes. Seven relative cover programs observed
in at least two distinct origins, including patterns from unsuccessful
D5 search. 15,597 verified pattern substitutions in 12 learned-arm
proposal trajectories (counts include proposals not chosen in final
proof, not 15,597 independent discoveries); 9 of those tasks solved.
Learned arm loses one checked solve (regression_fresh H2) compared with
empty, with paid-cap failure; no extra solves. Library is an experimental
option, not the recommended default. Compare proof cost and improve
proposal allocation rather than equating applicability with utility.

## Limits
14 general tasks remain unresolved in empty V188: 10 paid-cap failures,
3 dependent-domain/static-value failures and 1 unsupported optimum
with multiple active constraints. Input families and unit cases used
for development are not blind; fresh tasks authored by same researcher
after source freeze and designed to test both new mechanisms and breadth.
No independent generality or completeness claim. This is a substantial
advance, but four semantic constructors and sequential allocation
remain supplied, not arbitrarily composed or learned by the engine.
The old engine is not silently replaced; V187 path is explicitly
retained and receives remaining resources. Candidate compared to
baseline; no default branch replacement.

All local source, input, harness, training and scoring manifest checks
passed after primary. 34 remote source/input/learning delta blobs were
matched against local Git blob hashes before final publication. Raw
per-process logs and full run certificates retained locally; publish
source, literal inputs, summaries, per-problem outcomes and selected
checked example certificates.
