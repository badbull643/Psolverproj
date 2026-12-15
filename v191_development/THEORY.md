# V191 — checked inference-program discovery

V190 searches partial proofs over authored procedures. V191 adds an
executable, data-level typed inference grammar. An instruction declares
an input sort, output sort, checked operation contract, parameter
instantiation and cost prior. Uniform-cost search over the sort graph
composes legal paths to scalar obligations, then resolves parameter
holes from the current denotation. The resulting certificate is the
data program, not a method label. Replay checks its instruction sorts,
concrete arguments and semantic contracts, never the proposal search.

Three examples of composed proof methods:
- Common injective carrier + homogeneous symmetric adjacency relation
  -> forbidden events -> indicator complement expansion
  -> forced paths contract into blocks -> frontier profile (or explicit
  edge-subset profile) -> factorial pairing. The local path contraction
  law says forced edges of a permutation form a linear forest. Its
  nontrivial paths each have two orientations. The profile computes
  weighted coefficients by number of forced edges; alternating
  factorial pairing is inclusion-exclusion. The frontier states retain
  degrees and component equivalence until final incidence.
- Scoped universal violation clauses -> project vacuous coordinates
  (keep one member for closed clauses to preserve vacuous truth)
  -> exact clause grounding -> absorb superset forbidden events
  -> natural or synthesized coordinate layout -> max-plus recurrence.
  The same layout grammar can operate on a separately grounded graph.
  Rank/size/degree and a new integer binding feed typed arithmetic
  and tuple expressions. Estimated frontier width and work rank
  candidate coordinate representations; recurrence checks the exact
  permutation and forgotten-variable invariant.
- Rational real polynomial denotation -> active equality selection
  -> exact algebraic intersection -> solve linear dual stationarity
  -> support identity. The witness is a checked algebraic expression
  AST, not an executable string; replay does not repeat root search.
  All original guards and active equalities, nonnegative inequality
  multipliers, affine objective, quadratic Taylor identity premises
  and PSD combined Hessian are checked. Arbitrary unequal quadratic
  Hessians are allowed by the certificate, but the current intersection
  proposer is limited to two-dimensional finite intersections.

Discovery training synthesizes and checks programs on exposed or
small curriculum literals, then erases numeric bindings (including
witness, order parameters, grounding slots and active guard indices).
The stored method has typed rule sequence and relative layout AST
families only. On new obligations, the learned proposal is instantiated
relative to new structure and replayed. It cannot supply an answer.
The empty arm can discover the same sequence from the sort graph.

Limitations: primitive semantic laws, type graph, structural guards,
search cost priors, layout expression generator and recurrence
implementations are authored. Thus this is bounded method composition,
not invention of arbitrary axioms, and the grammar search still runs
inside a V190 worklet with internal sequential parameter exploration.
The frontier profile kernel and algebraic identity laws are trusted
shared code. Some calls to symbolic algebra are not granularly metered
or preemptible. Reuse generalizes proof programs, not fully verified
universal theorems about all conceivable inputs; every application
checks its premises. The agenda uses greenlets and process-local meter
redirection; solve unrelated tasks in separate processes.
