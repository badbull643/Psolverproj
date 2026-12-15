# V141 · Typed compositional agenda and quantifier transport

15 December 2026. Standalone from V140. Previous status:
runs/v141_development/V140_STATUS.md. No new ordinary evaluator opcode,
primitive proof-kernel inference, original encoding change, default
solver change, or specialized optimization algorithm. Added opt-in
typed forward construction agenda and portable register DAGs. It is a
new composition agenda with its own typed action catalogue, not yet
integrated into the existing V130 proof agenda or its learned controller.

## 1. Freeze and typed agenda

Frozen tests/fixtures/v141_agenda_composition.json and four new
encodings before implementation. Universal training identical to
V140: directed_gap N6, repeat_unary N5, redundant N5; 128 original
feasibility truth values. Validation 1,024 subsets (N8/N8/C01 size3).
Coverage training: cover_interval N5, cover_directed N5, 64 truth
values; fresh N7/N7 validation 256 subsets. Neither C04 nor C11 nor
reference forbidden/neighborhood sets used in synthesis or selection.
C11 and the V140 ten original transfer cases are exposed held-out
diagnostics. Separate constructed empty-fiber and wrong-quantifier
controls and earlier nested-existential abstention exercise scope.

The two finite input adapters expose ordered rows/predicate/coordinate
domains for independent universal subset chains, or independent
ambient and selected axes/predicate for two nested quantifiers
(Q over finite ambient D, Q over S). These are manually specified
input interfaces, not autonomous syntactic analysis of arbitrary
problems. All source domains checked static finite, distinct and
portable, ground <=128, ordered assignments <=600k, arity <=4 for
universal chain; terminal must be Boolean-shaped and independent of
S (one admitted static inner quantifier may itself contain others
within bounds). Reject nonstatic, unbounded, shadowing, dependent
and unsupported terminal constructs.

Forward agenda stores typed ordinary term registers. Any applicable
action may be scheduled when operands appear:
- typed Boolean negation; conjunction/disjunction of goal predicates;
- collect over an ordered family, generic comparison-filtered family,
  or a local selected-element domain;
- image over coordinate indices, ordered rows or ambient axis;
- forall/exists independently over another row (comparison), element
  domain, or rows/family (goal).
Comparison roots use generic strict containment from cardinality and
membership; input roots include original terminal, coordinate and
index ranges and membership literal. Actions emit ordinary terms.
Repeated collects, images, quantification and shared subexpressions
are permitted when type-compatible, not fixed recipe slots. Negation
simplifies double negation. Cost counts unique reachable action nodes
(DAG), not expanded syntax. Stable cost queue, cost cap 10, max 2500
accepted registers / 12000 trials / 40000 queued; dedup intermediate
families by exact observed values across training contexts, other
non-goal terms by exact syntax, goal continuations by truth values.
Observational equivalence is a search heuristic, NOT a universal
equivalence theorem. All reached matching goal expressions scored
before continuation dedup; post-synthesis restrict proof format to
a single nested quantified membership literal (including duality).
Explicitly retain rejected/unadmitted goals in evidence. Score admitted
goals via ordinary finite minimum/witness of (row count, element
occurrences, DAG cost, stable index), then independently certify
selected procedure. No supplied winning program or reference sets
during synthesis. Score structural, not measured compute.

| search | trials | accepted registers | generated goal expressions | matching goals | transport-format eligible | selected DAG |
|---|---:|---:|---:|---:|---:|---:|
| universal | 4224 | 789 | 2403 | 32 | 7 | 10 |
| coverage | 3152 | 739 | 1460 | 35 | 7 | 7 |

No queue/trial/register cap hit; bounded by cost<=10 and observational
quotients; not exhaustive over all ordinary compositions. Universal
score (8,14,10,24), fiber score (7,14,7,5); measured search CPU
16.30s and 10.37s respectively (one observed run).
Universal reached 88 family, 340 row-filter, 336 goal continuation
registers; coverage 66 family, 312 filter, 343 goal registers.
Distill only reachable registers, with shared dependencies mapped to
one instruction, validate typed earlier links, content name, and exact
roundtrip minimal DAG. Keep root roles as input rather than literal
training data. Transfer executes 10 or 7 instructions without re-running
agenda search. This is a typed *term construction* program, not a
V126 proof-register procedure.

## 2. Transfer and new frontier C11

Both learned programs independently certified on training, validation
and fresh transfer. Universal selected program produces exactly the
V140 ten minimal support sets, witness/bounds and optimizer accounting
(C04 dim4 complete 1080 conflicts, 18..49 still unresolved).
The finite C11 original coverage predicate, previously out of scope,
has ambient word axis and existential selected center axis. The
coverage program, trained on unrelated integer relations, constructs
ordinary neighborhoods by collect satisfying elements, image over
ambient rows, and inclusion reduction; forall row exists chosen
member. No C11-specific operation or known answer supplied.

| C11 length, distance=1 | ordered pair visits | retained neighborhoods | literal | V141 min interval |
|---|---:|---:|---|---|
| 2 | 16 | 4 | 2 | 2..2 |
| 3 | 64 | 8 | 2 | 2..2 |
| 4 | 256 | 16 | 4 | 4..4 |
| 6 | 4096 | 64 | not exhausted | 10..14 |

Length six has 64 candidates, 2^64 original subsets. Complete
neighborhoods checked against literal pair evaluations; upper 14 is
an original-checked hitting-set witness and lower 10 follows from
existing V139 maximum-complement upper bound. No claim of optimal
10 or 14. Original source unchanged. Applying complement is a generic
semantic transport: any S meeting every neighborhood iff G minus S
avoids containing any entire neighborhood, so min |S| = |G| minus
max |G minus S|. Reuse V139 maximum_search on the same positive
forbidden-support representation; map bounds and witness back and
check original. Empty neighborhood correctly establishes no feasible
cover in constructed control; no attempt to greedily optimize an
empty conflict. Earlier unsupported_nested now represented with five
singleton neighborhoods, exact ordinary unrestricted subset count 1,
no inappropriate monotone cardinal minimum backend. Wrong-quantifier
transfer fiber_universal with same input root interface explicitly
rejected (quantifier/polarity mismatch), even though it is within
finite admission; separate engineering test of the correctly
composed forall/forall/absent case passes. C02, C05, C06, O12, signed
abstain in this agenda; C05/C06/signed remain supported by the separate
unchanged V140 local-dependency composition. Alternating general
quantifier chains, arbitrary signed dependencies, unbounded scope
and open-ended interfaces remain out of scope.

## 3. Reusable elementary proof obligations

New finite certificate is not a primitive projection-specific axiom.
First check exact ordinary source family construction against independently
enumerated original terminal evaluations (with original variable
names). Guard/range and collect/image law justification in THEORY.md.
Universal source family = supports of all violating ordered tuples;
fiber source family = image of ambient points to satisfying inner
elements (exists) or refuting elements (forall), including empties.
Then replay each typed action in distilled program and reconstruct
single nested quantified literal signature, using De Morgan duality
for negations at each level. Require same signature as source.
Normalize tuple/set rows by exact element support.

For arbitrary nested Q_outer Q_inner row membership literal, prove
both directions of candidate/source family transport via ordinary
closed forall-exists inclusion obligations. Inner exists is
upward-monotone in row support; inner forall downward-monotone,
regardless of polarity. Outer forall requires every target row have
a source row whose truth implies it; outer exists requires every
source row have a target row whose truth it implies. If family equality
already established use ordinary equality check. For nonidentical
families evaluate ordinary inclusion-witness query and independently
verify exact finite inclusion. This is a general elementary
representation-transport principle tested on all four quantifier
combinations, positive/negative literals and empty families. No
full global subset enumeration needed for C04 or C11 frontier.
Replay rejects wrong signature, missing witnesses, tampered proof
queries, data or program links. Twenty tiny training/validation/
transfer cases also independently evaluate ordinary full predicate
equivalence. Keep old proof kernel unmodified: these are new
finite semantic proof certificates + supplied structural laws,
not fully discharged general first-order proof terms in V130.
No hidden claim of general logical completeness.

## 4. Paid acquisition (negative result)

Time fresh original compile+query vs learned representation
construction + certificate + independent replay + materialized
predicate compile+queries. Candidate subsets from deterministic
original domain enumeration cycled for 1/8/32/128 queries, 3
rotated paired reps, all truth vectors equal. Training 60 paired
rows across 5 contexts, validation 60 across 5 fresh contexts.
Search/learning acquisition is separate sunk cost; per-use
transformation and checking fully charged. For each class fit
the smallest workload threshold at which median prepared cost
beats original on *every* training context at that and all
larger tested query counts. Otherwise skip. Neither class
admitted any of 1/8/32/128 thresholds; no purchases on validation.
Sum of per-context/query-group median CPU ms on validation:

| class | original | prepared including verification | gated |
|---|---:|---:|---:|
| universal | 3.052 | 93.785 | 3.052 |
| fiber | 2.195 | 34.713 | 2.195 |

Tiny cheap literal workloads and repeated certificate replay make
representation preparation expensive; do NOT claim a speedup.
Measured times observational and machine-dependent, not deterministic;
fit only training rows, and replay checks gate arithmetic. Timing
control does not estimate frontier optimization benefit, since a
literal predicate evaluation is not the same as complete combinatorial
optimization. No total-cost learned default planner or deployment
buy decision; explicit bounded experiment. Need persistent checked
representation reuse and richer cost model over full solve horizons,
including construction/verification, search and possible repeated
uses, not just structural row count or cheap predicate evaluation.

## 5. Next

- Integrate term construction actions as first-class applicability /
  return obligations with existing symbolic proof agenda, not parallel
  subsystem forever. Derive input decompositions rather than explicitly
  providing universally quantified or two-axis interfaces.
- Distil overlapping register fragments across both procedure families,
  independently verify local elementary lemma applications; extend
  proof kernel only with smallest justified reusable principles.
- Improve finite proof cost: reuse checked steps for unchanged
  materialized representation and exact context, while preserving
  independent replay and witness checks; measure total solve cost.
- Broaden compositional synthesis to alternating domains and signed
  dependencies by decomposing into general relation and quantifier
  operations. Keep C04/C11 as diagnostics, do not add bespoke solvers.
- Continue negative-control and independent held-out family testing.

## Reproduction

    PYTHONPATH=. python -m unittest discover -s tests
    PYTHONPATH=. python tests/replay_v141_experiment.py
    PYTHONPATH=. python tests/replay_v140_experiment.py

Raw agenda rows, selected programs, ordinary proof queries, transfer
bounds and paid-cost measurements under runs/v141_development.
Deterministic replay rebuilds both agenda searches and names, 5 training
+ 5 validation + 10 universal + 6 fiber transfer records, negative
and 5 scope abstentions, verifies gate arithmetic. V140 inherited
replay retained and rerun, all previous source encodings and existing
engine modules unchanged.
