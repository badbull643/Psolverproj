# V129 · Recursive symbolic obligation planning

15 December 2026. Standalone checkpoint derived from V128. Prior status:
runs/v129_development/V128_STATUS.md.

## Implementation

- psolve/planning.py provides bounded backwards matching of a requested
  concrete result against the output patterns of certified V127/V128
  guarded definitions. Output matching determines a partial substitution;
  jointly match available original premises to complete missing hole
  bindings. Input patterns then become concrete subobligations. Explore
  different choices of binding-producing premises rather than assuming a
  fixed input order. No arbitrary unknown term or ungrounded guard is guessed.
- Recursively solve fully instantiated input facts. Original facts, single
  checked logical elimination, existing V126 procedure calls on roots, and
  optional direct exact polynomial/equality certificates on root subsets
  supply leaves. Scoped universal inputs require an alpha-compatible original
  root; no universal assumption is manufactured. The original declarations or
  explicitly linked integer membership evidence still govern numeric sorts.
- Search is memoized by exact goal, remaining depth, and blocked ancestor
  goal keys; separately cache root-only leaf proofs across ancestor sets.
  The ancestor check rejects recursive dependency cycles. Each successful
  definition application is expanded to existing primitive steps linked to
  proved child results and independently checked as it is appended to the
  original-context archive. No hypothetical subgoal is appended as a root.
- Exact inference interning shares common DAG nodes. Run the V125 proof
  optimizer over the checked archive and select joint results by steps,
  work, or original assumption support. Recombination preserves exact
  premise syntax, and can produce a valid joint proof that differs from
  the originally discovered recursive call tree. The objective minimum is
  over the recorded proof frontier, not globally optimal over mathematics.
- The portable dom_planned_proofs term domain exposes proof-frontier rows,
  ordinary minimum and existential witness queries. Reports contain verified
  archive, audit records linking concrete definition calls to its earlier
  proof references, selected original-context bundle and resource statistics.
  verify_report rechecks exact call expansions and checks that selected
  inference edges belong to the recorded archive (allowing proofopt's exact
  syntactic recombination); kernel proof replay requires neither planner nor
  certificate search.
- Ordinary synthesis: opt-in Grammar(planning=True) introduces an exact
  target-requested plan action. goal_grammar adds a fact request, or for
  set bounds, explicit numeric bound and unary predicate requests extracted
  from the original universal syntax. Each action exposes only the selected
  result, expands the proof into an existing procedure import, and works
  both with and without incremental information/proof-optimization scope.
  Ordinary path existence, replay and final bound certification remain
  unchanged. The action uses the minimum recorded step count (then work and
  support). A planning budget failure is deferred while other queued forward
  paths are examined; if none succeeds, report budget_exhausted.
- Optional PSOLVE_BACKWARD_PLANNING=1 enables planned actions in the
  existing ordinary set reducer and procedure session. Without the option,
  the pre-existing grammar encodings and behavior are preserved.
  Grammar.without('planning') ablates the action; without('plan_direct')
  ablates its direct algebra/equality leaves. Removing a primitive continues
  removing composite definitions relying on it.

## Exposed evaluation

Fixture tests/fixtures/v129_backward_planning.json hashed before
implementation. Definition selection/certification precedes transfer:
four of the five exported definitions came from V128 discovery, and the
remaining sign-strengthening schema was synthesized from an explicit
abstract contract (not independently learned from a raw problem family).
The fixed tests demonstrate the following:

| Control | Result |
|---|---|
| Recursive guard construction | Three primitive steps: unname, strengthen sign, multiply. One planned synthesis action; forward depth 1 fails, deeper forward succeeds. |
| Joint goals | Shared sign proof, three joint steps vs four separately; leaf-cache reuse. |
| Information trade-off | Shortest uses 2 premises/1 step; minimum support uses 1 premise/2 steps. |
| Missing guard | Unresolved in grammar, no proof. |
| Cyclic identity | Recursive dependency rejected; no proof. |
| Quantified transfer | Three-step certified upper bound, fresh binder/domain. |
| Prior reusable V126 procedure | Two-step leaf feeds one-step scaling contract. |
| Exact arithmetic leaf | Prove guard from stronger sign premise without an explicit strengthening definition. |
| Resource limit | unresolved_budget, not a mathematical negative. |
| Ordinary set reducer | Bound 17 via planned action; size 2 feasible, size 18 infeasible, oracle agreement. |

167 tests (157 inherited, 10 new). Independent replay of 13 ordinary
planning minimum queries, 18 definition-call audit records, nine selected
kernel DAGs, ten ordinary synthesis queries, three scoped snapshots and
two ordinary reducer bound certificates. V125, V126, V127 and V128
experimental exports independently replayed.

Regression details in runs/v129_development/regression_summary.json.
The inherited 12-case fixed suite retained all eight positive proofs.
Three previously depth-exhausted negatives now return budget_exhausted
with planning enabled; one stays negative within depth. No new positive
proofs in those four cases. This is increased search cost, not improvement
on those negative controls. The ordinary small numerical suite uses a
2-second per-case cap and is sensitive to runtime noise; compare only
completed results for value agreement. Planning remains opt-in.

## Limits

Finite grammar, default recursive depth four, 2048 trials, 256 goal
states, 16 alternatives per goal, 512 archived primitive steps; V125
optimizer has its own limits. Depth applies to backward construction,
not necessarily to a recombined proof's derivation shape. Unbound variables
can only be grounded through original premise matches, not inferred by
inventing an intermediate witness or general narrowing/unification search.
A scoped universal input needs an original matched premise. Legacy
procedures and single primitives are root-only leaves; direct arithmetic
leaves are target-directed over original fact subsets with explicit sorts.
Macros, learned lemmas, and other prior forward operations continue in
ordinary synthesis but are not independently invertible by this planner.
No unrestricted nested binder extension, recursive definition induction,
learned priority or guaranteed runtime improvement. No broad unseen
statistical benchmark. Planning is a proof search strategy, not an axiom.

## Next step: V130

Cost-directed, proof-carrying backward search over *partially instantiated*
contracts: allow intermediate symbolic witnesses and jointly solve their
bindings from derived facts; maintain an explicit agenda and lower-bound
cost estimates instead of exhaustive depth recursion. Reuse planned proof
DAGs as candidate contract/definition discovery examples, re-certify and
measure their transfer. Prioritize search efficiency and negative-case
resource behavior before deeper quantified-domain expansion.

## Reproduction

From checkpoint root:

    PYTHONPATH=. python -m unittest discover -s tests
    PYTHONPATH=. python tests/planning_experiment.py > runs/v129_development/planning_experiment.json
    PYTHONPATH=. python tests/replay_planning_experiment.py runs/v129_development/planning_experiment.json
    PYTHONPATH=. python tests/planning_inherited.py > runs/v129_development/inherited_controls.json
    sha256sum -c runs/v129_development/FROZEN_SHA256.txt

For small regression, set the same V125 macro/lemma/rewrite libraries,
V126 procedure library and V128 combined definition library as the V128
checkpoint, enable PSOLVE_PROOF_OPTIMIZATION=1 and
PSOLVE_BACKWARD_PLANNING=1, then run tests/small_regression.py.

Final numerical comparison: V128 49 done / 9 timeouts / 2 errors; V129
(planning enabled) 48 done / 10 timeouts / 2 errors, in both the initial
and final runs. All 48 jointly completed values agree. C11 cap 4 became a
timeout (partial value still 4). Other nonfinal timeout values are not
certified answers. This is a measurable completion-count reduction on
this exposed capped regression, so no performance improvement is claimed.
