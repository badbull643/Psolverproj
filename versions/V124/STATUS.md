# V124 · Incrementally maintained scoped symbolic information

15 December 2026. Standalone development checkpoint based on V123. This
milestone moves the shared typed comparison index into a carried, branch-local
proof store. It is a first unification of expression representations, facts,
type links, proofs, obligations and available mathematical operations. No new
lemma or equation scheme is promoted in this checkpoint.

## Implementation

- `psolve/scoped.py`: each reached search state has a scoped append-only
  primitive proof DAG rooted at the original obligation assumptions. Visible
  fact registers point to stable DAG fact IDs. Selected primitive, macro,
  equation and class-aware lemma actions import checked primitive steps;
  identical step/premise records reuse existing IDs. Internal equality
  explanations and selected proof dependencies are retained, but intermediate
  proof facts are not silently made visible as outer actions.
- `Graph.fork` copies mutable union-find, node/reference, cache and proof
  containers; immutable expression and proof records are shared. A child
  starts from the prepared parent graph, **not** the speculative graph used
  to enumerate candidate actions. Siblings cannot inherit each other's
  accepted conclusions, typing or equality unions. A selected proof must
  correspond to an offered action and to the original context. Public proof
  programs independently replay by the existing kernel.
- Incremental admission: inspect a newly visible comparison; when a visible
  integer membership establishes a numeric sort, recheck pending untyped
  comparisons and requests. Intern only newly encountered expression
  witnesses, merge certified equalities, retain previous graph node/proof IDs
  and saturation application cache. Selected equality proof dependencies may
  also be interned if typed under visible evidence. An unchanged graph skips
  saturation entirely; a dirty graph re-runs the bounded V122 saturation and
  congruence rebuild, retaining previous unions and witnesses. Speculative
  lemma matching works on an isolated fork. This is incremental *state
  maintenance*, not a fully incremental per-match saturation algorithm or a
  structurally shared persistent union-find.
- The kernel check has been factored into a single-step verifier
  (`obligations.checked_step`) used by both append and full replay. No new
  proof rule. Every appended step is checked on its actual earlier references;
  exact existing steps may be reused. Candidate local cost slicing need not
  re-run the entire verified ancestor DAG on every proposal; selected steps
  are checked on import and exported programs replay independently.
- State snapshots expose verified relation classes, opaque facts, exact
  visible proof IDs, proof DAG step count and root assumption indices per
  visible fact, and request statuses (exact, equivalent class available,
  equality available, untyped, open). Independent checks reconstruct
  partition, scope-visible rows and request statuses from the root context,
  primitive proof steps and graph union evidence. A snapshot verifier checks
  soundness, not completeness or reachability by a particular action
  schedule; portable proof-path replay checks the latter separately.
- Ordinary finite term domains `dom_scoped_facts`,
  `dom_scoped_obligations`, `dom_scoped_actions`, `dom_scoped_routes`.
  The first two read a verified snapshot; the latter two replay a portable
  reached path and expose actual available symbolic actions or conditional
  theorem routes. Ordinary set-of/min terms select visible facts, inspect
  not-yet-exact requests, count missing inputs and select recorded proof
  costs. In the delayed guard example the same scale lemma route goes from
  one missing input to zero after unname; the established guard transports
  across the certified zero identity and all premise proofs replay under
  the original context. Proof costs count sliced original-context kernel
  steps, not V123 local incremental action costs.
- Optional `Grammar(information=True,incremental=True)` integrated into the
  existing ordinary dependent proof-program domain and SetReduction via
  `PSOLVE_INCREMENTAL_INFORMATION=1`. Default V123 behavior unchanged.
  Deliberately disable structural set-key quotient in incremental mode:
  equal visible fact sets can retain different proof dependencies, e-node
  knowledge, or resource histories. No unproved state equivalence assumed.
  A separate test exposes two proofs of the same visible fact with distinct
  assumption dependencies; both paths survive. This increases branching in
  some controls and is a target for V125, not a claimed universal speed-up.

## Development evidence

119 focused unit tests passed (108 inherited and 11 new). Tests exercise
late typing, sibling isolation, speculative candidate isolation, graph/proof
ID carry-forward, unchanged-graph saturation skip, primitive/macro/equation/
information integration, portable scoped queries, exact proof dependency
rows and tamper rejection. Saved proof paths/programs independently replay;
prior V123 exported experiment also replays.

### Frozen separate development evaluation set

12 designed cases specified and hashed before V124 implementation
(`tests/fixtures/v124_scoped_evaluation.json`; SHA recorded in
`evaluation_freeze.txt`). No cases were added to the learner; no catalog
changes. This is an exposed fixed development set, not independent blind
held-out evaluation.

| Case | V123 | V124 |
|---|---|---|
| Delayed named equality | proved | proved |
| Delayed integer sort | proved | proved |
| Delayed product congruence | proved | proved |
| Delayed noncanonical premise | proved | proved |
| Newly typed alias | proved | proved |
| Missing equality link | bounded nonconstruction | bounded nonconstruction |
| Missing sign guard | bounded nonconstruction | bounded nonconstruction |
| Named equivalent sign | proved | proved |
| Unknown numeric sort | bounded nonconstruction | bounded nonconstruction |
| Strictness not inferred | bounded nonconstruction | bounded nonconstruction |
| Requested congruence | proved | proved |
| Three-wrapper integer bound | proved | proved |

All eight positive results and four expected bounded-negative outcomes agree.
The requested-congruence certificate shrank from 14 to 12 kernel steps;
other positive certificate lengths match. With the conservative no-quotient
choice, the three-wrapper bound explores 41 generated states instead of 14.
There is no mathematical falsity claim for negative rows.

### Controlled proof-state carry-forward

Same six selected fact-adding transitions, requiring both named equality
and learned arithmetic, while exposing available actions at each prefix:

| Metric | V123 rebuild per prefix | V124 carried state |
|---|---:|---:|
| Graph constructions | 6 | 1 |
| Saturation runs | 6 | 3 |
| Saturation class-match checks | 628 | 202 |

These counts are instrumented along the same selected path, **not** across
the entire BFS tree. V124 has six transition forks, four saturation skips
(including inspection of final state), three preparation forks, and nine
reuses of identical imported proof steps. Graph node/step cumulative reuse
counts in raw evidence count repeated inherited occurrences. Six catalogues
are still built; V124's 509 catalogue match checks are separate from
saturation checks. A dirty graph can still revisit every class. No general
runtime or memory improvement claimed. In a cold early implementation the
ordinary SetReduction hit the existing 0.125s learned-attempt deadline.
Eliminating redundant ancestor replay and exact step import repetition
enabled the final recorded control without changing the time budget.

Ordinary integer-set bridge: every member x satisfies x<=x*x+0+0 and
x*x<=7, so the loose upper bound 7 narrows the space. V124 proves it in
5 symbolic actions, 9 kernel steps, and actual configured SetReduction
returns size 2 true (oracle {1,2}), size 3 false; both traces contain an
incremental information action. The original condition is still checked
after narrowing.

### Regression and independent replay

60 unchanged exposed small requests with nominal 2s limit, parameters capped
at 3 and 4. Same six inequalities and nine equality schemes:

| Configuration | Done | Timeout | Error |
|---|---:|---:|---:|
| V123 | 48 | 10 | 2 |
| V124 | 49 | 9 | 2 |

48/48 jointly completed values agree. C11 cap 4 completed with value 4
(previously timed out with partial value 4). O07 cap 4 remains timeout with
changed partial value; errors are the inherited real enumeration cases.
Timing-sensitive controls, no speed or generality guarantee.

Independent V124 evidence replay verifies 23 program occurrences, 18
positive synthesis queries, 8 bounded negative queries, 22 scoped snapshots
(137 visible fact occurrences, 33 union occurrences, 93 stored kernel step
occurrences), 22 ordinary scoped queries and 6 bound certificate occurrences.
Counts refer to serialized occurrences, not unique theorems.

## Scope and decisions

Branch-local monotone positive knowledge of one root obligation, not
arbitrary nested assumption scopes or nonmonotonic reasoning. Numeric
comparisons remain binder-free exact rational-polynomial; nonnumeric facts
remain structural. States retain one selected proof history plus verified
internal evidence; multiple alternative routes are exposed but unselected
proof alternatives are not accumulated persistently in accepted states.
Graph fork copies mutable containers (not a shared immutable persistent data
structure), and catalogues still recompute applicable lemma matches at each
reached state. Proof history can legitimately alter finite search cost and
available represented witnesses, so no semantic quotient. Budget:
4 saturation rounds per changed graph, 128 retained concrete witnesses,
16,000 match checks per saturation/catalogue, 1,536 retained kernel steps
per branch, inherited polynomial limits. Resource exhaustion remains
unresolved. More graph reuse along paths does not imply reduced global search;
the fixed suite is exposed, not blind. No OR-Tools, full 20-problem 60s run
or external held-out set. Previous GitHub write denied; no push.

## Reproduce

From extracted root enter versions/V124. Python 3.12 + NumPy.

```sh
sha256sum -c runs/v124_development/evaluation_freeze.txt
PYTHONPATH=. python -m unittest discover -s tests -p 'test_*.py' -v
PYTHONPATH=.:tests python tests/scoped_experiment.py
PYTHONPATH=. python tests/replay_scoped_experiment.py runs/v124_development/scoped_experiment.json
PYTHONPATH=. python tests/replay_information_experiment.py runs/v124_development/information_experiment.json
D="$PWD/runs/v124_development"
PSOLVE_SYMBOLIC_LIBRARY="$D/v119_promoted_library.json" \
PSOLVE_LEMMA_LIBRARY="$D/promoted_information_lemmas.json" \
PSOLVE_REWRITE_LIBRARY="$D/promoted_shared_rewrites.json" \
PSOLVE_INCREMENTAL_INFORMATION=1 PYTHONPATH=. python tests/small_regression.py
sha256sum -c runs/v124_development/FROZEN_SHA256.txt
```

The manifest freezes source, tests and evidence. Re-running experiments into
included files changes hashes.

## Next milestone (V125)

Build proof optimization over the carried state: preserve multiple certified
derivations of the same fact, maintain Pareto frontiers of proof DAG size,
root information dependencies and supplied computation cost, optimize
through ordinary minimum/exists terms, and investigate sound state
equivalence only where future applicability, budgets and costs are preserved.
Compare with the same frozen development suite and introduce independent
evaluation before any further promotion claims.
