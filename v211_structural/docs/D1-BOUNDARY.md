# V211-D0 strict discovery — proposed development kernel

Daniel approved elementary addition, subtraction, multiplication and exact
division, with elementary logic/comparison. Exponentiation, modulo, integer
floor division, abs, aggregate/cardinality evaluation and all derived
mathematical procedures are not primitive. No prior mathematical catalogue.

This is a **development-only implementation candidate**, not a passed discovery
test or a primary freeze. The first executable scope is a literal closed
Boolean claim in the inherited V185 syntax. A positive existential can be
proved by constructing a candidate witness *expression* using the same grammar
as every task, then proving its membership and substituted predicate. No
universal closure by finite enumeration. Unsupported claims abstain; incorrect
claims must never be accepted. No supplied solution, function fitting,
whole-expression evaluator, mathematical search over a domain, or precomputed
truth table.

## Exact mathematical allowlist

- Atomic operations on explicit typed scalar literals: `add, sub, mul, div,
  eq, ne, lt, le, and, or, not`. Exact numbers are integer or Fraction;
  Boolean is a distinct type. Division uses inherited exact rational
  representation; native fraction normalization is part of representation,
  not exposed as a solver-visible GCD algorithm. Numeric comparisons never
  coerce Booleans. No automatic unary negation or absolute value.
- Fixed logical introduction rules: `truth, and-intro, or-left, or-right,
  exists-intro`. Existential introduction requires an explicit closed
  witness term, proof of membership and proof of the capture-safe instance.
- `integer-member`: the defining condition of the existing integer interval
  carrier, for one explicit integer literal. Each nonmissing endpoint
  generates a separate ordinary comparison proof obligation. It does not
  enumerate, choose, bound-search or aggregate over the interval.
- `elementary-replace`: equality congruence in a term context, at a supplied
  path, for one closed elementary literal application. The replacement is
  checked against the single approved operation. The resulting proposition
  is a new explicit obligation, not an automatically evaluated answer.
- The historical V116 logical operation objects are recovered; their
  `substitute`/instantiation syntax is available as structural machinery.
  V116 universal elimination/conjunction elimination are not exposed as
  active proof-rule leaves in D0, because D0 has no assumption-context search.
  No unchecked axiom is admitted.
- Structural operations: B atom/symbol/constructor/access, immutable
  interning, portable DAG, pattern binding, AST parsing, lexical substitution,
  explicit proof binding and premise composition. These manipulate syntax,
  not the semantic contents of a domain.

The checker receives a proof and its task, verifies each explicit local
inference and requires every premise. It does not choose witnesses or proof
paths. The only supplied ground arithmetic occurs in one literal primitive.
The search records the actual elementary operation when proposing a
replacement; replay verifies that claimed step, not an opaque solver.

## Generic discovery infrastructure

Recovered V178 `comps` and its cost-stratified syntax idea, stripped of
vector evaluation and finite contract rows. Syntax candidates are generated
with the approved arithmetic signatures over input literal syntax and the
fixed foundational constants 0,1, no arbitrary integer-range generation,
domain iteration or evaluation of the grammar's expressions. V118
DependentPaths breadth-first action-prefix search is adapted to an explicit
B-object frontier so it can be checkpointed. The states are pending proof
obligations and decisions, not partial assignments to a mathematical domain.
All locally applicable proof rules are offered; open-goal order and
breadth-first exploration are declared supplied generic scheduling priors.
V121 structural path code is adapted without polynomial validation; V116
capture-safe substitution is byte-preserved. V204 pattern matching is
recovered with all host dispatch physically removed.

This deliberately does not include the V210 scalar recursion, literal
semantics, prior learned catalogue, old proof checkers, solvers, training
teachers, mathematical reductions or finite enumeration helpers. Syntax for
disallowed mathematical operators is still representable but has no
evaluation rule. Representability is not capability.

## Important scope and admission warning

D0 supports an initial **solution-discovery** question only. It does not
discover reusable recursive programs, promote a library, prove general
universals, solve arbitrary value queries, or claim mathematical minimality.
The generic candidate syntax grammar is bounded, not complete. It can prove
simple explicit expressions by successive local steps; such a proof is a
development correctness check and is NOT autonomous mathematical discovery
merely because it is checked. An independent primary scorer must distinguish
genuine constructed witness/proof from such expression execution, and reject
answer-bearing encodings. A primary design must be frozen before Daniel or
an independent curator supplies new statements.

D0 adds elementary logical introduction glue not found as a standalone
archived kernel and adapts archived traversal/matching, grammar and
frontier plumbing. This is researcher-supplied infrastructure, not an
autonomously discovered operation. Its specific integer membership definition
is declared mathematical foundational semantics (not search) and subject
to Daniel's review. No mathematical procedure is claimed learned.

## Exact output distinction

Development output `certified_claim` means same-kernel proof replay succeeded.
It does not mean independent primary discovery or external validation.
No Level 2 or Level 3 claim. A primary oracle must be outside the worker and
must never communicate results back to it.
