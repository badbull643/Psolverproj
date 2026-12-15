# V189: typed compositional proof programs (G1)

A closed literal term has a scalar denotation. A finite lowered goal
has coordinate carriers, a conjunction of constraints, additive score,
nonnegative multiplicity factors and one aggregate. The checker
interprets explicit proof instructions with typed input and output;
it does not rerun the discovery scheduler.

* lower: construct a finite goal from a closed term.
* project: V187 exact congruence demand, CRT fibre multiplicities;
  preserve the trace and recurse on the transformed goal.
* product: reconstruct independent factor-scope components; combine
  count by multiplication, existence by conjunction, optima by sum,
  and totals by mass-weighted sum. Each component has a child program;
  total has separately checked mass and score-sum children.
* fibre: exact integer polynomial fibre partition. Finite differences
  reduce degree, and monotone integer edge runs allow exact binary
  searches for sign changes. Intersect sign intervals, affine congruence
  progressions, and evaluate count/total/extremum algebraically.
* network: materialize local factors by exact tables or local fibres.
  Compile closed scalar DAGs to data-only closures. Check specified
  sparse joins and bucket reductions using the appropriate semiring.
  Applies directly on a projected weighted carrier. No original
  object-space enumeration is required.
* statistic: generate residual targets and local relation masks;
  share identical typed local truth tables, cache frontier transitions
  and interval summaries separately from target vectors. A recurrence
  is a checked elimination order. An existence witness is separately
  validated. A dual combines exact additive inequalities and proves
  infeasibility by product-domain minima (without numerical LP).
* aggregate: materialize a finite ground outer carrier; substitute the
  outer value capture-avoidantly, recursively prove its closed inner
  condition. For extrema, sort all exact objective values and prove
  all earlier candidates infeasible, then one attaining candidate.
  For counts and totals check all children; decisions may short-circuit.
* logic: compose checked closed scalar subprograms through exact scalar
  semantics, checking short-circuit coverage.
* hyper: compile universal subset quantification into forbidden tuples
  via negation-normal form, exact DNF and local polynomial fibres.
  Condition the hyperedges by selected/excluded variables, regenerate
  pair conflicts after every split, and validate the witness and
  complete upper-bound partition tree. This is a sparse grounding
  plus a conditional bound program, not a sum-free-specific theorem.
* chart: restrict a positive definite quadratic inequality to a proposed
  rational affine chart, form an algebraic support witness, and check
  the full original completed-square identity and dual signs. All
  original restrictions must hold at the attaining witness.
* cover/lazy: explicitly lifted V188 preferred bounds and V187
  continuation semantics (typed contracts). Retain the full V188 engine
  as a separately accounted fallback for unsupported/expensive proposals.

These operators form a recursive instruction language: project to
network, product to independently synthesized transformations, and
outer aggregate to dual/witness/recurrence, for example. The checker
receives the selected proof, not a goal label. Inference laws and the
economic proposal order are still supplied; search is not unrestricted
theorem invention. Current automatic scheduling is structural and
recursive, but does not exhaust all legal permutations and has no
completeness guarantee. Sparse graphs, higher polynomial degree,
and huge nested or real problems can exhaust the resource bounds.

Learned programs are relative local materialization fragments: guard
root operation, arity, relative fibre coordinate. They can originate in
a constructed local factor even if later contraction fails; each
instantiation must prove its own polynomial fibre obligations. No
answer data is used for learning. A library may only prioritize a
candidate, never authorize unchecked transformations.
