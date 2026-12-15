# Gap audit: what the notes contain that the engine (V104–V112) left out

**14 December 2026 · Claude, at Daniel's request.**

**Sources read:** `docs/NEW_CHAT_HANDOVER.md`, `docs/RESEARCH_DIRECTION.md` (all addenda V77–V103),
`RESEARCH_STRATEGY_GUIDE.md` (§4–§6), the V25 master handover, the V100 and V22 reports, and `docs/VERSIONS.md`.

**Already carried over:**
- the verbs: restrict, compare, combine, collect, transform, reverse, group, repeat, name;
- naming and the library;
- payoff-based time sharing (V94, in V111);
- necessary information (summaries, indispensable conditions);
- description certificates;
- small cases and sequence naming;
- constraint learning with the exact solver.

| Id | Item (source) | Status before V113 |
|---|---|---|
| A1 | Witnesses choose among always-available operations, with escalation when the chosen one fails (V76, V91) | only for ordering sequence pieces |
| A2 | Certified failures eliminate whole operation families; uncertified ones only escalate effort (V65, V98) | only for the old formula families |
| A3 | Operations generated from certificates (compose + reverse), pruned by the certificate (V99) | missing |
| A4 | Push a witness to its boundary case (V97) | missing |
| A5 | Invent the example that resolves uncertainty (V56) | missing |
| B | Symmetry: automatic finding, orbit languages, exact symmetric solving, subgroup choice, ceilings (V81–V89) | translation only |
| C | Structure as hints and cuts for one strong solver; automatic window cuts (V85, V93) | missing |
| D1 | Bridges as level-2 objects with lift and return (V22, V100) | missing |
| D2 | Thomsen-style certificate that a whole level cannot help (V100) | missing |
| D3 | Lost-information certificate (V20, V100) | an ambiguity count only, never used |
| D4 | Rival explanations with abstention (V100) | missing |
| D5 | Naming functions by a defining relation, including inverses (V103) | sequences only |
| D6 | Acceptance only on strict improvement of the certified profile (V101) | missing |
| E1 | Interaction theory: residual equivalence (N147), the guide's top roadmap item | missing |
| E2 | Representation invariants and admissible recodings (N148) | missing |
| E3 | Cheap transformation discovery: graph, spectral and residual methods (N150) | missing |
| E4 | Lower bounds from irreducible interactions (N151) | missing |
| E5 | A structural profile instead of one difficulty number (guide §5) | missing |
| F1 | Implications between questions, certified (V79b) | missing |
| F2 | Ask the question that splits the possibilities most evenly (V82) | missing |
| F3 | Intermediate questions (V59, V60) | missing |
| G1 | Continuous optimisation adapter, with saddle witnesses and local repair (V90–V91) | missing |
| G2 | Orderings and scheduling adapter (V95) | partial (local search only) |
| G3 | Law discovery adapter: dimensional quotient, transform, combine (V96–V103) | missing |
| G4 | The quotient move: arithmetic structure hidden by the format (V78–V80) | missing |
| H1 | The V26 grammar: seven families with legality and return obligations | Separate and Abstract missing |
| H2 | Derive transformations from what the answer must preserve (V32) | missing |
| H3 | What can be safely forgotten (V37) | only conditions |
| H4 | When two variables should be one object (V55) | hole merging only |

What V113 does with each item is recorded in `versions/V113/STATUS.md`.

## V123 update (15 December 2026)

**Closed at state-local scope:** typed comparison-class sharing, lemma
matching on all canonical e-nodes, checked transport of established operands
and requested conclusions, exact-witness alternatives, ordinary candidate
proof-cost and missing-premise queries, verified information snapshots,
re-use of graph-generated proof programs as fresh learner observations.

**Open:** incremental scope-aware proof store across transitions, semantic
state quotient with congruent transition/return predicates, arbitrary
predicate and binder equivalences, global proof-cost optimality, necessary
semantic information, learned cost/scheduling, countermodels beyond the
existing finite controls, independent fixed evaluation set, timing
regressions and broader exact arithmetic. Default behavior stays structural.

## V124 update (15 December 2026)

Closed at branch-local monotone scope: stable kernel proof-register identity,
carried expression/fact knowledge, exact-step reuse, typed delta admission,
isolation of speculative and sibling state, ordinary reached-state
fact/obligation/action/requirement queries, independently verified snapshots,
fixed separate exposed development cases.

Open: truly persistent shared graph data structures, incremental match
indexes, alternative proof retention/Pareto dependency optimization,
sound cost- and resource-preserving state equivalence, nested scopes,
arbitrary operations and broader expression semantics, learned planning
and genuinely unseen independent evaluation.

## V125 update (15 December 2026)

Closed within bounded exact-proposition archives: alternate proof
retention, labeled root-support and weighted-work optimization, true
joint-DAG cost, independently verified selected and reduced-context
proofs, ordinary term optimization of those proofs, reuse of earlier
inference instances with later alternative premise proofs, exact
operational-state identity in optimization mode.

Open: global proof optimality, semantic necessity of assumed information,
semantic state equivalence, general binders and arbitrary predicate
equivalence, reusable parameterized optimized procedure objects,
learned work and scheduling estimates, persistent shared structures,
resource-conserving match/optimization indexes, broader unseen evaluation.
Numerical timeout regression remains; optimization is opt-in.

## V126 update (15 December 2026)

Closed for bounded straight-line register constructors: mixed-rule
symbolic abstraction from verified primitive DAGs, explicit binding
and sort applicability constraints, new-context replay, joint outputs,
call wiring/composition, exact common instruction elimination, ordinary
structural minimum selection, synthesis over prior procedure calls then
abstraction of the successful result into a new reusable definition,
optional normal-solver integration.

Open: arbitrary program body search/equivalence, conditional and recursive
procedures, broad abstraction including arbitrary binders and unbound
goal-driven operands, general cost/coverage model, learning schedules,
persistent shared structures, global proof optimization, semantic
information necessity, broader unseen transfer evaluation. Current
structural optimization is a fixed finite transformation family, not
general self-modification or autonomous recursive improvement.

## V127 update (15 December 2026)

Closed within bounded binder-free exact-ring contract grammar: explicit
abstract procedure definition space, symbolic return checking without
concrete source mining, ordinary multiobjective definition selection,
input support restrictions and re-certified projection, common-contract
return equivalence, finite case coverage and guarded portfolios,
ambiguity rejection, import of prior numeric instruction schemas for
new abstract intermediates, guarded normal-solver action integration.

Open: direct synthesis of contracts rather than supplied cases;
binder-safe quantified patterns and explicit sort-evidence abstraction;
arbitrary program and semantic equivalence, totality/cost with
unbounded inputs, full certificate discovery, global search completeness,
branching/recursive bodies and learned scheduling; independent unseen
evaluation and asymptotic performance. V127 retains bounded productive
first-return definitions and finite case coverage, not universal
procedure equivalence or autonomous general recursive improvement.

## V128 delta

Closed within explicit finite grammar: discovery of required input
subsets, alignment and generalization across examples, sufficient guard
repair with conditional replay, one-level quantified abstract contracts,
and explicit integer membership sort links. Integrated ordinary forward
definition application and set-bound reduction. Still open: recursive
backward scheduling of obligations, minimum joint guard proof costs,
multi-guard/weakest-precondition discovery, nested binders and
quantified returns, semantic rather than structural generalization,
and broad unseen evaluation. See STATUS.md for limits and V129 plan.

## V129 delta

Closed in the restricted grammar: recursively prove fully grounded
guarded-definition input obligations; reuse legacy procedures and exact
arithmetic leaves; memoize recursive subproblems and common root proofs;
reject cycles; optimize joint proof support and work in verified archive;
integrate backward plans as ordinary proof-producing synthesis actions
and reducer requests. Open: symbolic holes grounded by derivation rather
than original root matches; richer scope and binder planning; global
cost-directed agenda, partial-plan learning and promotion; negative-case
resource performance (three inherited bounded-negative statuses became
budget-limited with planning enabled); broad unseen benchmark. No claim
of global optimality, unrestricted generality or speedup.

## V130 delta

Closed within bounded first-order comparison/named fragment: symbolic
partial bindings across recursive contract goals, derived intermediate
matches, cost-ordered agenda, shared leaf catalogue, and direct two-stage
plan-to-definition distillation with fresh transfer. Still open:
semantic/narrowing search, partial scoped/domain variables (scoped
root-call fallback only), larger procedure/contract families, automatic
sub-DAG selection and promotion curriculum, robust global cost lower
bounds, broad held-out transfer and consistent negative-case runtime
improvement. No new kernel rule and no claim of autonomous self-improvement.

## V131 delta

Closed in bounded exposed grammar: automatic mining of connected
single-output sub-DAGs including intermediate facts, proof-carrying
boundary extraction, paired recurring families, separate validation
portfolio optimization with negative gate, disjoint fresh transfer and
second learning round using the automatically selected first library.
Open: agenda probe cost actually increases in tested promotions; need
context-aware dispatch, agenda-effort selection and negative-resource
improvement. Joint-output fragment learning, semantic matching,
automatically generated training curriculum, independent broader benchmark,
and unrestricted symbolic scope remain open.

### V132
Addressed V131's agenda overhead via conservative context filtering,
structural dispatch and agenda-specific validation selection: 3085 ->
1195 charged probes on fixed learned-library transfer controls; no new
additions selected for either agenda round, despite forward compression.
All new proofs retain existing kernel verification. Remaining gaps:
terminal join limitations when tags are producible, bounded incomplete
search, per-instance cost ranking and fairness, growing indexing and
certification costs, broader families and autonomous curriculum,
multi-output/scoped learning. Not a blanket speedup.

### V133
Implemented learned context routing over five checked agenda strategies,
ten finite candidate policies, and resource-reserving/reclaiming fallback.
Preserved 21/21 positive transfer proofs; positive charged probes 467 ->
270 (best fixed lean 284). Actual all-case 3963 -> 3714; four negatives
still budget-open. The objective does not reward unresolved cases for
early exhaustion. Forced reduced-grammar fallback finds a checked proof;
no natural positive fallback rescue on selected transfer policy. Current
scope is fixed caller-designed feature/strategy families, per-goal
selection, bounded context transfer, not online learning, arbitrary
policy invention, per-subgoal adaptive scheduling or autonomous
curriculum. Search counter savings do not guarantee elapsed-time savings.

### V134
Added checked-lineage observation and bounded rule/subgoal utility,
shared dual-heap exploration and ordinary finite guidance selection.
Positive transfer probes 1247 -> 951, all 29 positive proofs preserved;
all cases 6373 -> 5979, six negatives remain budget-open. Neutral
control equals baseline. Joint shared proof 50 -> 116 is a regression.
Training traces contain 642 censored accepted offers, excluded from
reward denominator. Current credit is correlational, not marginal
causal utility; per-goal policy may disrupt useful bindings, and
lookup/heap/feature overhead is not modeled by charged probes.
Remaining work: uncertainty-aware joint-goal policies, counterfactual
credit, richer diverse tasks, scoped/multi-output symbolic learning,
autonomous curriculum and online adaptation without kernel changes.

### V135
Introduced paired bounded control interventions (action-only, goal-only,
combined lineage, structural joint-goal ordering, structural joint plus
action guidance, baseline), factorial interaction observations on equal
checked-cost solutions, and conservative context-specific admission with
abstention for unseen/unsupported classes. Policy selection is ordinary
finite minimum/witness; updated policy data is compatible with V133's
staged routing. No new inference. Remaining gaps include individual
decision intervention (common precise frontier snapshot), counterfactual
state resumption, calibrated uncertainty, joint dependency/cost lower
bounds rather than overlap hints, learning new control features and
task selection, independent diverse benchmark, negative proof coverage,
and full accounting of search-control overhead.

### V136
Added replay-addressed full decision snapshots; exact common-prefix
reconstruction and one selected pending-goal intervention; branch-local
proof/caches/queues, bounded continuation resource accounting, explicit
censored/incomparable outcomes, measured local effect, capture/replay
experiment price and conditional amortization. Optional single-decision
profile under ordinary finite policy selection. Primary gate correctly
learns zero routes and retains V135; no speedup claimed. Remaining:
cheap actual fork/resumption, multiple decisions and action-order
interventions, choosing experiment points by information/cost rather
than supplied first-eligible threshold, robust cheap estimates, online
budget allocation, active curriculum, broader independent cases.

### V137
Actual in-process exact-prefix fork/resume, original state isolation,
checked completed fork adoption, charged fallback within the aggregate
online caps, single- and two-pilot acquisition, cheap rigid-mask feature
screen and training-only gate. Exact archived continuation equality,
small positive net probe result for validation-selected single trial,
no positive result for ungated pilots. Remaining: persistent rather
than copied mutable frontier, no portable raw-state trust, measurement
of full computation including copying and checker, state/site selection,
multi-decision/action-plan exploration, safe partial branch reuse and
general acquisition calibration. Synthetic exposed results not an
independent broad benchmark. Explicit API not default Agenda.

### V138
Rolling scan of up to six actual popped decision states and at most
two retained alternatives, independent fixed/adaptive counterfactual
diagnostics, learned conservative admission and ordinary symbolic
minimum/witness, max-two paid pilots under shared caps. Exact verified
primitive DAG suffix import after failure (not state/cache merge).
Supplementary context-specific ordinal reservation trained using
primary training data, tested on fresh exposed symbols/variants.
Primary chosen fixed policy buys first eligible on all six adoptions;
supplementary reserved policy demonstrably buys later. Adaptive proxy
can stop productive branches; partial reuse verified only in forced
controls. Small timing control shows rising CPU despite fewer probes.
Open: incremental/persistent state, full-cost acquisition, richer
interventions and sequential scheduling, calibrated information proxy,
automatic feature and curriculum selection, robust learned partial
reuse, broader independent task transfer and ordinary runner integration.

### V139
Opt-in shared state and scope-local exact cache ablations: canonical
record equality and independent original proof checks on 16 paired
tasks; selected V138 transfer and forced import controls replayed.
Only partial persistence (mutable heaps/indexes/ledgers still copied);
full-cost learned acquisition and general task transfer remain open.
Combined reserved CPU improved but remains slower than matched
optimised skip; sharing-only regressed. Explicit finite universal subset
projection provides complete witnessed forbidden sets without sampled
completeness inference. Reifies projected ordinary term and semantic
relation, not a kernel rule or learned representation selector.
C04 dim3/4 remain open at 9..13 and 18..49; generic upper bound is weak.
Only two existing transfer encodings plus constructed controls tested;
C02/C11/O12 outside fitting, correctly abstain. S-dependent universal
terminals (C05/C06) not yet handled; arbitrary non-hereditary constraints,
tighter certified bounds, learned representational transformations,
policy choice/cost and default runner integration remain open.

### V140
Ordinary composition of product, substitution, collect, image,
membership and quantification discovered within a supplied 576-recipe
grammar using 128 original training truth values, selected by ordinary
minimum/witness, transferred to all ten V139 instances with identical
support sets, search accounting, lower/upper and witnesses. Separate
general local-membership composition handles former C05/C06 abstentions
and signed/ambient controls; noncardinality objective retained. Exact
finite semantic checks and 5823 existing elementary instantiation steps
across 19 transfer cases, no new logical rule or term opcode. Retained
conditional instance evidence not a discharged general proof of
equivalence. Recipe grammar/control and local dependency construction
still manually authored, no open-ended operation invention, no
primitive-kernel proof of semantic theorem, no general treatment of
alternating/inner subset-dependent quantifier scopes. C04 and size7
C05/C06 remain bounded; signed constraints correctly avoid monotone
solver. Future: smaller reusable proof/term obligations, open
compositional search and learned applicability across more distinct
tasks; do not extend with a bespoke projection axiom. Default engine
and total-compute acquisition unchanged.

### V141
Typed forward term-construction agenda, not fixed recipe slots;
4224/3152 trials and 10/7 action distilled DAGs, respectively,
ordinary minimum/witness on exact training truth tables. All ten
V140 avoidance transfers reproduced exactly; independently learned
coverage-like composition handles original C11 length2/3/4 exact,
length6 10..14 unresolved via existing complement maximization.
General finite quantifier transport checks both inclusion-witness
directions, source families against literal assignments and signature
via elementary duality; new semantic proof layer not V130
proof-kernel discharged theorem. Typed input adapters/catalogue,
semantic quotient and scoring remain supplied; not yet integrated
with V130 agenda, unknown alternating and signed scopes abstain
(V140 local route preserved). Distillation of reachable DAG, not
autonomous invention of primitives or learned cross-program
fragment contracts. Measured paid-use gate sees no win at 1–128
queries; no validation purchases. Need checked incremental proof
reuse/full solve cost and broader transfer, not new bespoke optimizer.

### V142
An opt-in in-memory agenda can resume depth/trial/time slices inside a
fixed retained ceiling. No portable serialized continuation or unbounded
fair scheduler; agenda cap can drop candidates, and type/value quotienting
still loses alternative paths. Timing is measured around live search and
not a hard real-time guarantee (check between candidate steps).
Names are mined from previously checked V141 programs; two manually
chosen admitted program families, a small fixed mining policy, and
manually specified typed root adapters remain. Neither mining nor named
search is wired into the V130 proof agenda/controller. Cache evidence is
per-process and exact source/parameter/program only; no cross-instance
proof reuse, general proof of a named fragment, or verification-free
import. Cold proof work remains real. No default solver change.

### V143
Self-application limited to finite ordinary min/witness on live
lane features and six prior-calibrated parameter policies; no
automatic discovery of arbitrary controller terms or integration
into V130 proof agenda. Fixed quantum, manually engineered features,
candidate policy constants, bounded source adapters and retained
queue/registration/depth cutoffs remain. Independent lanes incur
duplicate roots/literal tables/search; actual pilot acquisition
charged. Hierarchical name is a new factorization of an existing
terminal name. Matched pause controls needed to isolate effects
of allocation from early stopping. New encoding families test
quantifier orientations but only two small parameter contexts
each; larger exploratory transfer is not statistical evidence.
Backend abstains on three quantifier orientations even when
transport is certified. No completeness/optimality of search
or arbitrary-size bound claimed.

### V144
Purchase is one task-entry decision from seven previous cohorts,
not online benefit estimation, automatic retirement, or learned
arbitrary symbolic policy grammar. Coarse signature suffices in
tiny cross-validation, syntax features tie; many singleton
orientation folds use fallback. Mixed cohort features require
consensus/-1. Historical checked names retained; no new names
from heldout. Independent lanes duplicate literal tables. Initial
six withheld cases all easy and primitive-only cheaper in trial
count; do not overclaim reduced branches. Separate harder batch
is exploratory, model unchanged and separately hash-frozen.
Cost includes new pilot reruns after initial mixed-cohort error;
historical work and CPU caveats remain. Minimal forbidden families
irreducible only in explicit support-family form. V139 bound
search restarts at larger node caps, not resumable; N36 unresolved.
No default solver / V130 agenda integration.

## V145 gaps

Gate is a one-time explicit decision after a primitive probe, not
automatic policy synthesis, online name retirement or optimal resource
allocation. Evidence proves family slack only in admitted finite
transport order, not necessity or savings of naming. Exact-family gates
can miss syntax improvement, and slack can be removable by longer
primitive search. Gate reduced trials/setup but increased CPU against
both RR controls. Independent lane costs are heterogeneous. Unknown
activates conservatively. All six probe proofs found in first slice;
timeout/unknown unit-tested not a measured held-out cohort. The old
generic max and complement-min search can now resume in-memory;
counting and arbitrary objectives, durable frontier validation and
larger MAX_NODES remain open. N36 bounds 13..14 at 100k. No default
solver / V130 integration. No proof of global budget optimality.

Post-initial forced continuation specifically resolves the apparent
mixed_triple advantage: at equal 2176 shared trials, primitive-only
with forced continuation matches name-gated final score, whereas
default pause truncates it at 1408. Mixed_quad_gap gated search
matches cheaper primitive syntax at 4096. Thus slack is evidence for
continuing representation search, not sufficient evidence for buying
names. Need matched resource ceilings and progress-aware pause before
claiming genuine name benefit.

## V146 gaps

Task relation is real T data and ordinary queries emit descriptors;
host continuations and capability adapters remain explicit, and
primitive/named lanes themselves still use V143 internal allocation.
Exact structural reuse is not semantic equivalence/naming of tasks.
Dynamic workflow templates are supplied, not autonomously generated/
learned. No general optimal allocation: cardinality of disjoint ready
tasks is only a demonstrator, not time/value prediction; greedy equal
at actual order and meta search costs extra. Claims explicit harness
constraints, execution serial. Meta scope uses fixed bounded selection
not recursively self-optimising. No durable cross-process checkpoint,
no sandbox/guarantee for arbitrary unbounded task terms. Failed
dependencies remain unresolved. Original kernel and proof admission
remain unchanged; unsupported generic objectives still abstain.

## V147 gaps

Actual lane agendas and transport obligations independently reified;
inner agenda register actions and commit semantics still host
execution. Proof tasks separated but synchronously integrated for
exact parity. Only verified expansion identity within exact cohort,
not general semantic equivalence or cross-context proof reuse.
Shared population supports disjoint control scopes; fixed explicit
scope and allocation policies, serial execution, no recursion or
global cost-optimal allocation. Negative prefix fusion reuses exact
cached rejections; gate/window manually supplied and only one of
four cohorts had useful prefix. Fused graph CPU still above legacy
on that cohort. No learned task names, no durable task checkpoint,
no untrusted term sandbox. Early primitive pauses again misleading;
at forced later cap primitive matches named final representation.
No default path change.

## V148
One empirical task-level name learned; exact atomic decisions and
proofs preserved. No automatic discovery of objectives or grammar,
no arbitrary new task semantics, no cross-context proof reuse or
self-modifying kernel. Sample observational quotient can merge
expressions that differ outside sample; no exhaustive cost-minimality
theorem. Evidence highly concentrated in one training family.
Four fresh cohorts had zero useful negative-prefix opportunities.
Name success and CPU benefit are separate; still manually gated and
committed, fixed relational grammar, no new primitive. Candidate
generation can be much larger than evaluated budget; no complete
resource-bound or untrusted input containment.

## V149
Three generic grouping/run objective views seeded by host, two names
(one rediscovered, one new). All repeated multi-row support comes
from one prior family; other data supplies constraints, not proven
cross-family repeated opportunities. New trailing query usable for
live generic dependencies, but no learned mutation semantics.
Only old negative-prefix adapter eligible. Acquisition horizon and
transition floor are explicit assumptions, model calibrated from
one historical CPU pair and repeated source modes; no reliable
out-of-distribution benefit guarantee or optimal cost policy.
Primary runtime uses frozen Python decision; symbolic task selection
verified separately. No arbitrary objective invention, no unified
low-level composition/meta search, no self-modifying kernel. Local
lookahead may add cost and lose query-cache benefits. Test beyond
exclusion-like families; do not retune on these held-out controls.

## V150
Exact scoped pure-work evidence shared across five actual lane call
roles; generic ordinary term consumer demonstration. Typed equality
correction prevents Python numeric/bool equality collisions.
Store binding, scope and purity assumptions explicit trusted host
infrastructure; immutable portable facts distinct from changing task
state. No automatically discovered pure operation decomposition,
untrusted sandbox, semantic equivalence, durable cross-process
frontier or arbitrary mutation strategy. Prior exact guard remains.
Bounded live screen can abstain before synthesis, accepts one live
name on positive control; uses manually specified projection, forecast,
horizon and grouping grammar, no global cost-optimal exploration.
Longer search may reveal unseen opportunities. Cold vs warm cost,
whole execution CPU and no-op overhead require controls. Do not
conflate 97% fewer selected pure calculations with overall speedup.

## V151
Exact interning only for immutable None/bool/int/string/Fraction/tuple/
frozenset (ordinary encoded term/descriptor data fits). Hash collisions
are not equivalence. Cap fallback preserves the typed-wire path; no
eviction, cross-arena identity, persistence of references, semantic
equivalence, untrusted-code protection or automatic purity inference.
The live adapter seals candidate wire data and compares against the current
record, rather than making the older mutable agenda fully immutable.
Ordinary descriptor interning is a separate demonstration: population
submission still validates descriptors and computes portable IDs, and
population snapshots still serialize full relations. No new search
ability, no new mathematical primitive, no retuning of the old policy.
Measure full runtime, not only local evidence CPU, before extending the
representation to all task descriptors and relation projections.

## V152
Generic composition, exact portable subtree encoding and live projection
operate on bounded immutable typed data. Foreign references and distinct
typed set elements collapsing under Python equality rejected. Canonical
node pointers held independently of bounded source aliases. Unsupported
portable values, capacity exhaustion and mutable/noninternable public data
follow old portable paths. Generic task admission caches static validation
only, rechecks handler/depth/dependency conditions and base atomic
admission/parent/cap checks. Ordinary readiness and proof guards unchanged.
Two narrow default hooks in preexisting generic population and capability
modules expose request identity, preparation, exact comparison, and
projections. Original lane controller remains byte-identical.
No automatic proof purity inference, new mathematical information,
self-modification, cross-process reference persistence, arbitrary
semantic equality, or global speedup demonstrated. Symbolic evaluator
still uses portable tuples; subexpressions of ordinary term evaluation
can still be reconstructed. No incremental query evaluation yet.

## V153
Opt-in shared finite pure T codegen region plans and typed observed-value
memo. Supports only specified elementary finite terms; excludes
opaque/external proof/legality and unbounded domain operators, unsupported
immutable inputs, mutable raw inputs. Raw set constants whose portable
round-trip changes observed order use original T.fast. Observational
set key distinguishes actual iteration sequences; no digest-only result
trust, untrusted-code sandbox, cross-process persistence, or automatic
domain purity inference. Syntax/value arenas and bounded plan/memo
records (32768/65536 nodes, 2048 plans/helpers, 32768 memo records)
are count caps, not total byte bounds. Private finite domain/order
objects not retained between calls. Existing proof kernel and ordinary
mathematical search evaluator are unchanged. The new evaluator is used
in actual ordinary term tasks and optional symbolic readiness/choice,
with independent literal guards preserved. It is not yet common to all
solver computations. Whole input value equality can be too coarse for
changed rows whose relevant field is unchanged. No field-level
incremental invalidation or automatically learned profitable region
choice. Fine cache overhead often outweighs computation savings;
coarse work-bearing region choice was a documented post-hoc generic
alternative tested on new independent hold-outs.

## V154 gaps

Region evidence is reified and ordinary T decides exact reuse permissions.
Selection policy remains supplied and bounded; the meta task population
is isolated, not recursively scheduled inside the original graph.
Prefix cost is additional. Cheap false positives, drift without retirement,
and exact whole-row dependencies remain failures. The projection control
is manually composed, not discovered, not a universal proof. No new math
construction ability was established. Next: generic dependency
factorization with equality/independence validation and live evidence
reassessment, before broadening the evaluator into proof/search internals.

## V155 gaps

The V154 whole-row gap now closes by automatically checked static
path factorization, including actual changed task identities. The
candidate grammar is supplied; ordinary T selects a finite prefix
cover, exact substitution verifies abstraction. Dynamic indexing,
full object use, non-tuple/invalid paths, distinct source syntax,
semantic cancellation and adaptive retirement remain limitations.
No new representation search/proof solving ability. Real live
workflow transfer exists; the prior task workflow and self-scheduling
do not improve. Next explore independently verified equivalents
using existing elementary representation/rewriting machinery
(including algebraic dependencies), then live economic reassessment.
