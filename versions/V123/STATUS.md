# V123 · Proof-carrying symbolic information

15 December 2026. Standalone development checkpoint based on delivered V122.
Direction: extend the engine's existing capabilities to its own proofs,
requirements, mathematical operations and symbolic knowledge. No hidden or
externally held-out encodings were accessed.

## Implementation

- State-local shared expression graph seeded by all admitted typed numeric
  comparison operands. Established comparisons enter buckets keyed by their
  relation tag and ordered expression class IDs. Other statements remain
  structural. Requests seed expressions only; they do not assert truth.
- Certified lemma premises match over canonical e-nodes in each comparison
  class, with repeated holes consistently class-bound across premises. This
  works even when the cheapest concrete representative lacks the required
  operator shape. Required concrete premises are reconstructed by explicit
  equality transport, then the existing exact arithmetic certificate checks
  the instantiated result. Requested equivalent output syntax can also be
  produced in the same action. No new trusted proof rule.
- Local exact-witness joins preserve alternative existing syntactic matches
  so class canonicalization cannot force avoidable transport in the exposed
  duplicate-fact case. Candidate source transports and result constructions
  compare actual sliced kernel step counts. All recorded alternatives are
  exposed in the ordinary finite action domain; outer synthesis uses a
  cheapest recorded action for each exact conclusion.
- Backward conclusion matching exposes currently established, missing and
  unbound candidate premises. Established premises carry replayable proofs.
  Fully bound routes instantiate a certified theorem and reconstruct its
  conclusion class. Missing premises are conditional subgoals, not proof of
  global necessity. Both applicability and requirement routes have ordinary
  portable term domains; minimum/proven-witness queries use native term
  machinery. Example: missing nonnegative scale factor is discovered, then
  independently synthesized from a named guard.
- Information snapshots independently verified by replaying the shared graph
  proof DAG and rebuilding the complete comparison-bucket partition from
  established typed facts. All exported proof programs expand into the
  previous kernel; no dependency on the class matcher or learned libraries
  during checking.
- Optional `Grammar(information=True)` and process mode
  `PSOLVE_SHARED_INFORMATION=1`. Default legacy solve behavior unchanged.
  Only state-local fact classes are shared: outer program-space state keys
  stay structural, avoiding an unjustified global quotient.
- Learn two new inequality schemes: one from pairwise certified training
  proofs with an additive-shaped premise, one from the engine's own
  class-aware transitivity proofs across a zero wrapper. The latter can be
  applied with only a single kernel step by the old structural matcher, no
  graph required. Six total lemmas in the promoted catalog (four V120 plus
  two V123); nine V122 equation schemes carried forward.

## Exposed evidence

108 focused unit tests (96 inherited + 12 new). The ordinary symbolic domain
and both term evaluators independently replay portable queries. Tests reject
forged comparison classes, unlinked proof premises and absent typing,
distinguish strict/non-strict comparisons, retain exact cheap witnesses,
exercise request-only operands, and report budget exhaustion rather than
mathematical falsehood.

| One-action target | Structural | V122 shared normalization | V123 |
|---|---|---|---|
| a<=d from a<=b, c<=d, b=c | not found | not found | 3 kernel steps |
| a<=c from p<=c, 0<=b, p=a+b | not found | not found (also at depth 2 in unit control) | 2 kernel steps |
| a<=d+0 from a<=b, c<=d, b=c | not found | not found | 6 kernel steps |
| a<=d with both a<=b, a<=c and b=c, c<=d | 1 step | 1 step | 1 step |

The duplicate comparison case has 3 established inequality occurrences but
2 inequality classes: 9 possible ordered raw operand tuples versus 4 class
tuples for the two-premise transitivity lemma, one matched class proposal,
and a bounded exact-witness join to recover direct syntax. These tuple counts
are potential combinations before pattern checks, not measured runtime speed.
The independent alternative-cost example offers 1-step and 3-step certificates
for the exact target, plus alternative labels for a 1-step proof, and the
ordinary minimum and witness queries return cost 1.

For k*a<=k*b under a<=b, the scale route has one missing input (0<=k).
Wrong sign k<=0 does not supply the guard. With 0<=h and k=h the class-matched
route has zero missing inputs and constructs the requested result. With a
named guard 0<=k+0, the initial route still has one missing comparison;
ordinary proof-program synthesis constructs 0<=k in two actions, and the
full original goal is independently constructed in two actions (unname and
class-aware lemma application).

Three designed transfer controls, not learner observations, replay proofs
on fresh parameter/compound expressions; supplementary differential
evaluations agree on 7, 24 and 84 consistent exact rational assignments.
These are exposed constructed families, not genuinely held-out evaluation.

Integer-set bridge: every member x satisfies x<=x*x+0+0 and x*x<=7. Existing
constructive bound 7 is found in 7 outer actions by structural rewriting,
6 by V122 shared normalization, and 5 by V123 information matching. V123
uses 10 expanded kernel steps: fewer search actions does not mean fewer proof
steps. Ordinary configured SetReduction returns true for cardinality 2
(oracle witness {1,2}), false for cardinality 3, with information actions
in the actual trace. The bound is intentionally loose; the original
conditions are checked after narrowing. An early larger-catalog cold run
hit the 0.125s learned attempt deadline; caching verified deserialized
library definitions and skipping empty comparison contexts resolved the
recorded development control. Timings are not guaranteed.

Independent exported evidence replay: 6 certified lemmas, 42 program
occurrences, 22 synthesis-witness queries, 12 bounded-negative queries, 9
information snapshots (25 typed fact occurrences, 24 class occurrences,
10 union occurrences and 24 shared proof steps), 18 ordinary action/cost/
requirement queries, 5 minimum-cost existential witnesses, 8 bound
certificate occurrences. Counts refer to serialized occurrences, not unique
theorems. Earlier V122 evidence is bundled with the checkpoint.

## Regression

60 unchanged exposed small requests, nominal 2-second limit, fixed parameter
caps 3 and 4. Baseline V122 with 4 inequalities and 9 equality schemes:
48 done, 10 timeout, 2 errors. Final V123 with the inherited catalogs:
48 done, 10 timeout, 2 errors; 48/48 jointly completed values agree.
Final V123 with 6 promoted inequalities and 9 equation schemes:
48 done, 10 timeout, 2 errors; 48/48 jointly completed values agree.
O07 cap 4 timed out in all three runs with different partial values; these
are not completed answers. Both errors are the inherited real-domain
enumeration cases. The earlier V122 six-equation shared catalog completed
49/60; the previously reported C11 cap 4 timeout remains. Regressions are
timing-sensitive exposed controls, not evidence of speedup or held-out
generalization. All raw runs and the comparison summary are included.

## Scope and design choices

Exact rational-polynomial, binder-free ordered comparisons only; no merging
arbitrary predicates or quantifier scopes. Fact classes do not conflate
relation tags or orientations and are not a decision procedure for inequality.
Integer type evidence must be explicitly present or declared and is linked in
each generated proof; named membership must be derived first. Graph caps:
4 rounds, 128 concrete expression nodes, 16,000 match/alias-join checks and
1,536 generated proof steps. Exceeding cap interrupts the finite domain with
SearchIncomplete. Prior size/degree/arity limits still apply; unsupported
polynomial instances can be skipped. The graph is rebuilt per reached
structural state and cached by exact context and catalog; it is not yet an
incrementally maintained shared proof store across the search tree. Exact
alternatives are bounded joins over established syntax, not exhaustive
enumeration of all possible same-class expression choices. The cheapest
recorded local proof is not necessarily global minimum proof cost, and the
class partition can be incomplete. Requirement minima count missing inputs,
not minimal semantic information or proof difficulty. No arbitrary
guard discovery, SMT completeness, general runtime speedup, or benchmark
generality claimed. No OR-Tools, full 20-problem 60s run or genuine held-out
evaluation. Previous GitHub write access denied; no push.

## Reproduce

From extracted root enter versions/V123. Python 3.12 + NumPy:

```sh
PYTHONPATH=. python -m unittest discover -s tests -p 'test_*.py' -v
PYTHONPATH=.:tests python tests/information_experiment.py
PYTHONPATH=. python tests/replay_information_experiment.py runs/v123_development/information_experiment.json
PYTHONPATH=. python tests/replay_egraph_experiment.py runs/v123_development/egraph_experiment.json
D="$PWD/runs/v123_development"
PSOLVE_SYMBOLIC_LIBRARY="$D/v119_promoted_library.json" \
PSOLVE_LEMMA_LIBRARY="$D/promoted_information_lemmas.json" \
PSOLVE_REWRITE_LIBRARY="$D/promoted_shared_rewrites.json" \
PSOLVE_SHARED_INFORMATION=1 PYTHONPATH=. python tests/small_regression.py
sha256sum -c runs/v123_development/FROZEN_SHA256.txt
```

The manifest freezes source, tests and included evidence. Re-running an
experiment into an included report path changes the corresponding hashes.

## Next milestone

Incremental scoped information state and proof-cost planning: carry verified
expression/fact classes across transitions rather than recomputing them,
retain multiple proof DAGs and dependency costs per fact, use the ordinary
engine to select low-cost proof/information routes, and prove a sound state
quotient only for a return predicate and action language that respect it.
Prepare a fixed separately specified evaluation suite before further
promotion; assess generalization, branching and timing, not just exposed
controls.
