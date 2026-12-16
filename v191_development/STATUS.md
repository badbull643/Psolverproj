# V191 — frozen paired results

**Experimental G1 branch; no default promotion.** 564 isolated runs:
184 general tasks × three arms, plus 12 unchanged legacy construction
compatibility tasks. All 124 unit tests passed before and after freeze.
All six frozen digest manifests passed after the primary run.

| General measure | V190 baseline | V191 empty | V191 learned |
|---|---:|---:|---:|
| Inherited (174) | 168 | 171 | 172 |
| Post-library-freeze fresh (10) | 2 | 7 | 7 |
| Total checked correct (184) | 170 (92.39%) | 178 (96.74%) | 179 (97.28%) |
| CPU seconds, sum | 361.61 | 613.17 | 582.36 |
| Wall seconds, sum | 364.05 | 616.01 | 585.19 |
| Paid work, sum | 7,886,384 | 5,927,142 | 5,885,773 |
| Wrong certified answer | 0 | 0 | 0 |
| Replay error | 0 | 0 | 0 |
| Process failure / watchdog | 0 | 3 | 1 |
| New inference programs in accepted certificates | 0 | 15 | 16 |
| Learned method invocations in accepted certificates | 0 | 0 | 16 |

V191 learned gains nine checked solutions, no baseline-only losses:
+4.89 percentage points, with 25.37% lower nominal paid work but
61.05% higher summed CPU. V191 empty gains eight solutions, no losses.
The coarse work meter is not an equal-unit CPU metric. New eager
algebra imports and competing worklets affect process costs; the
higher CPU result is material and is not a wall-time speedup.
The four cold workers and internal six-second wall deadline permit
timing variance.

## Recovered problems

| Cohort/ID | Checked answer | Learned paid |
|---|---:|---:|
| regression_exposed/C5 | 19,521,035,238 | 13,542 |
| regression_fresh/C4 | 99,133,496 | 42,402 |
| v190_fresh/05 | 78 | 60,572 |
| v190_fresh/08 | -4 + sqrt(-53 + 8*sqrt(62)) + sqrt(62) | 655 |
| v191_fresh/01 | 100,150,978,723,568 | 19,280 |
| v191_fresh/02 | 7,307,894,845,454 | 96,852 |
| v191_fresh/03 | 592,033,631,304 | 160,103 |
| v191_fresh/06 | 153 | 136,294 |
| v191_fresh/08 | 8 | 674 |

The first two and fresh /01–03 construct the alternating profile of
forced linear forests. The subset cases project vacuous bound slots
before grounding. The real cases use algebraic active intersections
with a replay-checked support identity. On inherited v189_breadth/11,
all arms return 6,564,318: V190 229,183 paid, V191 empty 8,916,
V191 learned 8,903. This is a reduction in paid work, not a comparable
process time reduction (about 2.6 CPU seconds each here).

## Learning ablation

Source and training literals were frozen before training; 56 training
tasks (48 exposed, eight curriculum), 58 typed-start attempts,
12 checked proofs and four generalized methods. The library (910
bytes) stores typed sequences and relative layout expressions, not
specific numerical bindings, witnesses, task IDs, or answers.
Every invocation is checked on its new denotation; independent
scoring checks its sequence belongs to the frozen library.

Empty has 15 accepted inference programs: 10 forest profiles,
three algebraic support identities, two projected subset recurrences.
Learned has 16: 10 forest, four algebraic, two projected subset.
Fifteen of the learned invocations are outside the exposed training
tasks and five on fresh post-freeze tasks. The learned graph-layout
method appears in no winning primary certificate, so no primary
solve-rate contribution is attributed to it.

The learned arm solves one more problem than empty (v190_fresh/08)
and uses 0.70% less nominal paid work, 5.03% less summed CPU.
On the ten new problems both arms solve seven, with identical
coverage. The empty /08 run on inherited V190 literals hit the
deadline/watchdog; learned solved it. This single-run timing difference
is not proof of a distinct learned capability or robust causal
speedup. The main coverage gain comes from compositional inference
grammar itself, not the library. Repeat with multiple seeds/budgets
and independently sourced problems before claiming an enduring
learning advantage.

## Unresolved cases and process reliability

Three arms leave regression_exposed/D5, regression_fresh/D3,
v191_fresh/04 (cyclic adjacency), /05 (endpoint guards), and /09
(three-dimensional quadratic support) unresolved. V191 empty additionally
leaves v190_fresh/08 unresolved. Linear forest contraction currently
requires a common full bijection carrier and homogeneous path.
Three-dimensional witness generation is outside the current proposer.

Both V191 arms hit the external 10-second watchdog on D5.
Empty also hits it on inherited G5 (a correct verified answer file
was already written; clean replay and reference confirm the answer)
and v190_fresh/08 (unresolved). The frozen scoring contract counts
independently checked certificates even if the process later exits
abnormally and reports process failures separately. If clean exit
is additionally required, the empty arm has 177/184. A post-result
process shutdown problem is evident on G5; do not infer its precise
cause without profiling. No source or protocol change after freeze.

Unchanged legacy construction compatibility: 9/12. This arm is not
part of the general-task solve rate.

All new tasks are same-author, written after the library freeze,
not an independently blind evaluation. The 174 inherited tasks
were available during source development. The verifier shares trusted
recurrence and arithmetic kernels with construction. The rule graph,
primitive laws, layout grammar, proposal heuristics and type guards
are authored. The engine learns bounded proof-method compositions,
not arbitrary new inference laws.

## Audit

- Source and training-input freeze: b1e4224f5f65afad0a7ddb4aa4c7a341127338d3.
- Library freeze: de50fd2ff5e4a9b0f0190972263915ae20223bbc.
- Fresh-input/reference-program freeze: c364ed15d8569683c3ef977368bd4ae295a879b8.
- All answers and replay statuses: outcomes.csv.
- Independent fresh references: cases/references.json, audit/reference_fresh.py and audit/permutation_reference.cpp.
- Examples: eight selected learned certificates, with trace prefixes.
- Raw subprocess logs remain local; the Git delta contains per-row
  results, references, aggregate counters, selected certificates,
  checksums and the reproducible runner.
