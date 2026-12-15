You will translate a mathematics problem into a short encoding in a small term language that a solver program reads.
Translate literally. Do not solve the problem.

The encoding is Python, and it defines exactly two things:
  PARAMS = {...}      every number that appears in the problem statement, with a name
  PROBLEM = ...       one term that says what is asked

Building blocks (these are the only names available; no other Python functions or loops):
  param("name")                 a number from PARAMS
  var("x")                      a variable, used only inside a quantifier below
  Domains:
    integers(lo, hi)            lo..hi inclusive; None means no bound on that side
    reals(lo, hi)               real numbers from lo to hi; None means no bound on that side
    cells(rows, cols)           grid cells (row, column), numbered from 1; points(...) is the same
    subsets(D, size)            subsets of a finite domain D (size optional); with D = integers(None, None) and a
                                size, finite sets of that many integers
    sequences(symbols, n)       length-n tuples over symbols (a list or a domain)
    tuples(A, B, ...)           tuples with coordinates from the given domains
    permutations(D)             orderings of D, as tuples (index from 0)
    functions(D, C), colourings(D, k)   assignments; read with f[item]
  Quantifiers (x is a var, D a domain, cond a condition, t a quantity):
    count(x, D, cond)           how many x in D satisfy cond
    total(x, D, t, cond)        the sum of t over the x in D satisfying cond
    maximum(x, D, t, cond)      the largest t over the x in D satisfying cond
    minimum(x, D, t, cond)      the smallest t
    exists(x, D, cond), forall(x, D, cond)
    setof(x, D, cond)           the set of x in D satisfying cond
    image(x, D, t)              the set of values t for x in D
  Other:
    member(x, S), card(S), x[i], if_(c, a, b), abs(t)
    named("label", t)          give any part a name (optional; evaluation is unchanged)
    + - * / // % **, == != < <= > >=
    & (and), | (or), ~ (not), And(...), Or(...), Not(...)

What PROBLEM is:
  "How many ...?"                      count(x, D, cond)
  "What is the largest/smallest ...?"  maximum / minimum(x, D, quantity, cond)
  "smallest positive n such that ..."  minimum(n, integers(1, None), n, cond)
  "Is there ...?"                      exists(x, D, cond)
  "Prove that for all ..."             forall(x, D, cond)
  "Find all ..."                       setof(x, D, cond)
  "Find the sum of all ..."            total(x, D, x, cond)

Rules:
  - Every number in the statement goes in PARAMS, and the term uses param(...), not the number.
  - Objects take the most literal form the statement uses (a colouring stays a colouring).
  - The condition says exactly what the statement says. Do not add facts you derived, bounds, shortcuts, symmetry
    assumptions or the answer. Do not make the search faster.
  - Conditions use & | ~, not Python's and / or / not.
  - If the problem cannot be written this way (for example it is about real numbers or is a geometry proof), write
    only: OUTSIDE = "reason"
  - Reply with the encoding only, in one ```python block.

More forms:
  "a, b real numbers with a + b = 1; largest ab"   maximum(v, tuples(reals(None, None), reals(None, None)), v[0]*v[1], v[0] + v[1] == param("total"))
  "a set of 5 integers whose pairwise sums are distinct; smallest possible largest element minus smallest"
        minimum(R, subsets(integers(None, None), param("k")), maximum(a, R, a) - minimum(a, R, a), <condition on R>)
  "least n > 1 such that n^2 divides 2^n + 1"     minimum(n, integers(2, None), n, (2 ** n + 1) % (n ** 2) == 0)

## V123 symbolic information domains

- `dom_information_actions`: a canonical JSON descriptor of the local fact
  context, certified lemma/equation libraries, requested comparisons, graph
  mode and explicit limits. Each row is
  (index, kind, lemma identity, exact conclusion key, sliced kernel step
  count, established source indices). Use `information.action_query`,
  `information.minimum_query`, or an ordinary existential over
  `information.action_domain`. Recorded alternatives are retained; the outer
  planner selects a cheapest recorded candidate per exact conclusion.
- `dom_information_requirements`: a canonical descriptor with a target and
  the corresponding information context. Each row is
  (index, lemma identity, missing premise count, unbound premise count,
  tuple of (status, encoded premise or pattern)). The helpers
  `requirement_query` and `minimum_missing_query` use ordinary set-of and min
  terms. A minimum missing count is only over fully bound candidate routes.
- `Grammar(information=True)` enables shared comparison classes in the
  existing proof-program domain. A numeric fact goal seeds its requested
  operands automatically. `PSOLVE_SHARED_INFORMATION=1` enables the mode
  for the ordinary set reducer along with explicit learned catalogs.
  Default solver behavior remains unchanged.

## V124 scoped state domains

`Grammar(information=True,incremental=True)` enables a branch-local carried
state. Use `Y.initial(context,grammar)`, `Y.replay_path` and
`state.scope.snapshot()` to inspect its proof-carrying information.

- `dom_scoped_facts` accepts a portable verified snapshot. Rows:
  (visible index, exact fact key, class key or empty string, sliced kernel
  step count, root premise dependency indices, stable proof register).
  Helpers: `scoped.fact_query`, `scoped.minimum_query`.
- `dom_scoped_obligations` exposes (request index, exact request key, status)
  rows. `scoped.open_query` selects requests not yet exact; equivalent class
  availability is not confused with an exact visible conclusion.
- `dom_scoped_actions` accepts a root context, incremental grammar and legal
  action path. Rows are the V123 action row schema, with original-context
  kernel proof step costs. `scoped.action_query` exposes them.
- `dom_scoped_routes` additionally takes a target registered as a scope request.
  Rows contain a conditional lemma route and missing/unbound counts with
  instantiated premise keys. `scoped.route_query` and
  `scoped.minimum_missing_query` query the reached scope. Existing proofs
  in a route refer to root assumptions, not presumed new axioms.

## V125 proof frontier domain

- `proofopt.from_snapshot(snapshot)` extracts a checked primitive proof
  archive; `proofopt.archive(context,steps)` encodes a root-context archive.
- `proofopt.frontier_query(archive,targets,available=None,weights=None,
  limits=Limits())` constructs an ordinary finite set query over
  `dom_proof_frontier`. `proofopt.optimize` selects a minimum with objective
  steps, assumptions, or work and an existential certificate witness.
- `proofopt.verify_bundle` independently verifies the selected joint DAG.
  `proofopt.programs` returns separately replayable target slices;
  `proofopt.project_context` produces a verified reduced-premise context
  and proof for one selected target.
- `proofopt.collect` and `proofopt.optimize_goal` accept a root context,
  grammar, and exact targets, with explicit path and archive bounds.
  Distinguish path collection completeness from optimizer completeness.
- Enable with `Grammar(information=True,incremental=True,optimize_proofs=True)`
  or the ordinary reducer's `PSOLVE_PROOF_OPTIMIZATION=1`. The existing
  proof-program domain returns a checked minimum-step archive witness for
  a reached target when it improves the historical proof.

## V126 procedure definitions and calls

- `procedures.from_program(program)`, `procedures.from_bundle(bundle)`
  return (Procedure, original root indices). A portable definition is
  `Procedure.to_data()`, validated by `Procedure.from_data`. Core schema:
  arity, encoded instruction tuple, encoded ordered result registers.
  Instructions have operation, earlier semantic operand registers,
  earlier numeric-sort evidence registers and portable operand data.
- `p.applicability()` is a set-of query over
  `dom_procedure_bindings`, parameter `context_data` is canonical JSON of
  the exact context. `p.choices(context)` produces actual root operand
  tuples. `p.expand(context,indices)` returns primitive steps, result
  indices and replayed facts. `p.programs` returns selected single-target
  slices, still under the original context.
- `compose(arity,calls,results)` wires virtual external/result registers;
  each call is (Procedure, tuple of earlier virtual indices). Calls append
  only their ordered output registers to the virtual interface.
  `optimize(p)` returns a selected definition and portable ordinary
  min/witness query evidence over structural variants.
- `synthesize_definition(goal,library,env=None,max_depth=4,max_states=512)`
  searches over the existing procedure library then abstracts and
  optimizes the proof of its reached goal. Failed construction and failed
  abstraction are separate statuses. `Learner.observe` and `promote`
  provide explicit caller-local evidence collection.
- Use `Grammar(procedures=(p,...))` or `PSOLVE_PROCEDURE_LIBRARY` pointing
  to a `procedures.Library.to_data()` JSON file. Action tuple:
  (procedure name, output index, operand indices...). Each selected result
  expands into kernel steps; nonselected result conclusions are not
  automatically appended to the visible fact set.

## V127 definition contract and search domain

- `definitions.hole(i)` denotes an exact numeric pattern hole;
  `definitions.named(i,t)` uses a label hole. `Contract(inputs,outputs)`
  validates ordered binder-free formula tuples. Portable
  `Contract.to_data()` / `from_data`. `Contract.bind` checks concrete
  operands and declared sorts and returns required concrete outputs.
- `descriptor(contracts,intermediates=(),library=V.Library(()),
  limits=Limits(),operations=OPS)` encodes the abstract search grammar.
  `domain(data)` is `dom_procedure_definitions`, finite rows:
  (canonical core JSON, steps, work, information, coverage,
  tuple of case indices, tuple of used root slots).
  `select(data,objective='steps',min_coverage=1,available=None)`
  uses ordinary min/max and existential witness queries.
- `certify(contract,procedure)`, `verify_certificate`,
  `equivalent_on`, `project`, `invoke`, `verify_invocation`.
  Each selected body carries a portable independently replayable
  symbolic contract certificate. Concrete proof uses the old primitive
  kernel. Coverage counts declared cases, not arbitrary instances.
- `portfolio(data,max_bodies=3,max_trials=20000)` selects an
  ordinary minimum cover of explicit case contracts; `dispatch`
  tests concrete guards and picks a matching body, rejecting ambiguous
  returns. An open/budget status is not a negative proof.
- `Library.from_certificates` exports a guarded definition catalog;
  `Grammar(definitions=library.definitions)` or
  `PSOLVE_DEFINITION_LIBRARY` enables normal synthesis. Action tuple:
  (definition name, output index, concrete operand indices...).
  Concrete proof slices are accepted through existing procedure import
  and replay, so there is no V127 primitive inference rule.

### V128 inferred contract domain

`psolve.contracts.Example(FactContext, outputs)` packages an obligation.
`descriptor((example1, example2), limits=Limits(), repairs=True)` builds
the finite search descriptor; `domain(descriptor)` returns the ordinary
term domain `dom_inferred_contracts`. Rows are
(record index, missing guards, used inputs, steps, work, example count).
`select(descriptor, objective="information", max_missing=0)` returns a
minimum, witnessed selected record and completeness status. Set
max_missing=1 to consider explicitly conditional contracts.
`verify_record` checks the aligned projected contract and concrete
witnesses. `requirements(cert, context, outputs, known)` uses a tuple
of exact known input indices or None. `discharge` proves comparison
requirements before invoking, or returns an unresolved result.
Portability: existing definition library format, additional
exact_ring_scoped_contract kind. Use PSOLVE_DEFINITION_LIBRARY pointing
to runs/v128_development/combined_definition_library.json to include
V127 and V128 definitions.

### V129 planned proof frontier

`planning.descriptor(context, targets, grammar, limits=Limits(), available=None)`
serializes the root sequent, tuple of targets, guarded definition/legacy
procedure library and bounded search configuration.
`planning.domain(data)` is the ordinary finite `dom_planned_proofs`
term domain. Rows are V125 proofopt frontier rows (id, steps, work,
information, used root indices, result refs). `planning.select(data,
objective='steps')` returns a checked archive, call audit, minimum query,
witness, selected joint bundle and resource status. `verify_report` checks
archive/call/bundle linkage independently of backward search. For ordinary
synthesis pass Grammar(planning=True), and optionally plan_direct=False to
require prior certified definitions/procedures/primitive leaves rather than
direct target arithmetic. PSOLVE_BACKWARD_PLANNING=1 opts in to the same
action in the ordinary set reducer.

### V130 agenda and distillation

`agenda.descriptor(context, targets, grammar, limits=Limits(), available=None)`
declares partial obligation search; `agenda.domain(data)` is the ordinary
finite dom_agenda_proofs term domain with V125 frontier rows. Use
`agenda.select(data, objective='steps')` for verified archive, call audit,
minimum/witness and selected bundle. Grammar(planning=True,agenda=True)
or PSOLVE_AGENDA_PLANNING=1 enables the ordinary fast plan action.
`distill.descriptor(((agenda_descriptor, positive_report), ...))`
authenticates 2-4 distinct positive source plans. `distill.domain(data)`
is dom_distilled_definitions, rows (candidate id, steps, work, information).
`distill.select(data)` returns certified selected record; `verify_record`
returns a guarded definition after checking original source proof evidence,
alignment, direct abstract certification and concrete replay. Promotion
requires an explicit D.Library containing the verified definitions.

### V131 proof-fragment learning curriculum

`curriculum.Task(name, context, target, positive=True)` represents a
partitioned raw fact obligation. `run_round(train, validation, grammar,
limits=Limits())` constructs proof reports, extracts connected cuts, pairs
recurrent structures, certifies candidate definitions and selects an
eligible portfolio. `verify_round(report)` reconstructs the source cut
and candidate proof audits and checks selection against recorded/
reproduced validation queries. `transfer(report, tasks)` evaluates a
disjoint extra partition after selection, including previous/promoted
forward and agenda strategies. Use `D.Library.from_data(report['promoted'])`
and `with_definitions(grammar, library.definitions)` for further rounds.
`portfolio_descriptor(grammar, defs, validation, limits)` declares the
finite dom_curriculum_portfolios term domain; rows contain index and
lexicographic score tuple (negative proofs, budget-open negatives,
uncovered positives, work, information, actions, size, library work).
Ordinary term minimum/witness queries reject the first two nonzero
score components. Negative statuses are bounded search observations.

## V132 context dispatch and agenda portfolio
Optional grammar field `context_dispatch: true` requires both
`planning: true` and `agenda: true`. False is omitted for historical
descriptor portability. `dom_agenda_portfolios(descriptor)` enumerates
`(subset_index, lexicographic_resource_rank)` rows. See
`psolve.agenda_curriculum.descriptor/select/verify` and the experiment
fixtures; reports store all evaluations, bounded statuses and actual
kernel bundles. `verify(..., reproduce=True)` also checks search
measurements and ordinary minimum/witness reproduction. The separate
`stats.dispatch` accounts for fixed-context and dynamic index work,
closure, rigid skips, guard work and fail-open fallbacks.

## V133 adaptive agenda and policy domain
`priority: "actions"` in an agenda descriptor selects the action-count
queue heuristic; omit for historical primitive-cost order.
`Grammar.adaptive_policy` is an optional canonical JSON string with
kind agenda_context_policy_v1; it requires a matching context-dispatched
agenda grammar and is omitted by default. See strategy.make_policy,
validate_policy, descriptor, select, run, verify and verify_run.
The ordinary finite domain `dom_strategy_policies(descriptor)` has rows
(candidate policy index, lexicographic validation rank).
Report attempts include original checked descriptor, status, archive,
calls, witness and bundle; envelope and resource ledger preserve
root availability and bounded fallback. Full reproduction verifies
search measurements as well as proof evidence.

## V134 action traces and guidance
Optional agenda descriptor field trace=true exports action_trace;
omit by default. Optional grammar field action_guidance is a canonical
JSON agenda_action_profile_v1 string, bound to relevant full agenda
grammar. See action_learning.profile/validate_profile, descriptor,
select, evidence, verify and inspect_trace. The ordinary finite
dom_action_policies descriptor enumerates (candidate profile index,
validation rank) over fixed and learned guidance candidates. The
trace records accepted state lineage, original priority and cumulative
gain, actual pop queues, goal choices, candidate action events/probes
and checked completion IDs. Trace is execution evidence, not a
substitute for the kernel proof. Normal guided configuration loads
PSOLVE_GUIDED_GRAMMAR. V133 reduced pilots omit full-library guidance;
full/macro attempts may use it.

### V135: paired policy intervention objects (development API)

`psolve.joint_learning.descriptor(grammar, training, validation, limits)`
encodes disjoint finite caller-provided `strategy.Task` tuples and the
unchanged agenda grammar. `joint_learning.domain(descriptor)` constructs
`dom_joint_policies`, whose rows are `(candidate_index, objective_tuple)`.
Ordinary minimum and matching existential witness choose a validation-ranked
policy. The descriptor includes no transfer observations. The selected
profile is an optional canonical `Grammar.action_guidance` value with
kind `agenda_joint_profile_v1`, an agenda fingerprint, fitted V134 lineage
profile, context feature, default mode and sorted routes. Configure via
the existing `PSOLVE_GUIDED_GRAMMAR` file mechanism. V134 descriptors
and profiles remain accepted. Reduced V133 pilots discard the incompatible
full-grammar profile; full/macro stages retain it. A profile changes
search order only; exported proof bundles use the original kernel.

### V136: exact-state decision experiments (development API)

`psolve.decision.probe_descriptor(task, grammar, prior, limits)`
creates a traced V135 agenda descriptor. `decision.capture(data,
min_pop=2)` records a full portable pre-decision witness if an eligible
decision is reached during the deterministic incumbent run; otherwise
records no checkpoint. `decision.continuation(capture, "incumbent" |
"alternative", Quota(...))` reconstructs the original prefix, verifies
the entire checkpoint and runs a bounded continuation. `decision.pair`
records both outcomes, an ordinary minimum/witness over comparable
continuation costs, and charged experiment cost. The descriptor and
snapshot together identify a checkpoint; the digest alone is not proof.
`verify_pair(..., reproduce=True, min_pop=...)` replays both independent
continuations and checks evidence using the original context.

`decision.descriptor(grammar, prior, training, validation, limits,
quota)` encodes a finite policy experiment. The ordinary
`dom_decision_policies` domain exposes candidate objective rows, and
minimum/witness selects the validation winner. The optional canonical
`agenda_decision_profile_v1` wraps the V135 profile, uses at most one
decision change and accepts the existing PSOLVE_GUIDED_GRAMMAR mechanism.
Older descriptors preserve their behavior. The current checkpoint's
chosen mode is incumbent; the experiment construction facility remains
available for development.

### V137: live fork acquisition (explicit development API)

`psolve.fork.run(descriptor, Quota(...), mode, routes, min_pop=2)`
runs the same V135-described Agenda and optionally purchases live
continuations. Diagnostic mode reproduces V136 offline branches,
whereas online modes are skip, always, screen, gated, trial and
gated_trial. Records contain snapshot/digest, pure structural screen,
allocation, independently checked branch reports, copy-work counts,
ordinary minimum/witness selection, reason, adoption, original
report/counts, selected report, aggregate charges and avoided prefix
probes. `fork.verify(record, reproduce=True)` reconstructs the entire
execution; without reproduction it checks proof and accounting linkage,
not authenticity of all observational metadata.
`fork.purchase_policy(grammar, prior, quota, mode, routes)` returns a
canonical agenda_fork_purchase_v1 object bound to the base grammar;
`fork.run_policy(task, grammar, policy, limits)` validates and executes
it. This explicitly invoked runner is not a new default parser or
inference grammar; the existing composed V136 grammar is unchanged.

### V138: rolling opportunity and reserved purchase runners

`psolve.opportunity.run(descriptor, quota, mode, routes, prior_routes)`
supports diagnostic, skip, v137, screen_fixed, screen_adaptive,
screen_reuse, learned_fixed, learned_adaptive, learned_reuse.
Diagnostic records each actual site and retained alternatives, screen
checks, chosen opportunity, prefix counter/digest, branch reports,
adaptive horizon/progress, copy work and optional checked primitive
suffix imports. The complete snapshot is reconstructed live (digest
alone is not authoritative). Online total charges include all pilots
and original continuation or already completed adopted pilot. Imported
nodes conservatively double charged. `verify(record, reproduce=True)`
reconstructs actual observations; without reproduce checks archive,
proof, accounting and linkage, not authenticity of every observation.
`fit(tasks, diagnostics, adaptive)` and `admit(table)` derive routes.
`policy(...)` / `run_policy(...)` validate agenda_rolling_purchase_v1
against base grammar and V135/V137 lineage.

`psolve.reservation.fit(tasks, diagnostics, routes)` derives candidate
site ordinal observations per static context; `admit(table)` selects
ordinal reservations by finite ordinary minimum/witness. Validated
agenda_reserved_purchase_v1 wraps the learned-fixed runner.
`reservation.policy(...)` and `reservation.run(task,grammar,policy,limits)`
execute with an optional reserved ordinal. `reservation.verify(...,
reproduce=True)` independently reconstructs decisions. Unknown context
uses rolling learned-fixed. The primary and supplementary exported
policies are separate. Neither modifies the default Agenda or proof
kernel; ordinary composed V136 grammar remains untouched.

## V139 explicit APIs

Use `psolve.incremental.scope(mode)` around a single symbolic execution
(mode legacy/shared/cached/combined); yielded scope.stats gives actual
work counters. Outside a scope the default remains legacy. Logical
records preserve historical copy_work counts. Proof verification does
not memoize acceptance.

`psolve.projection.descriptor(term, parameters)` produces an exact
encoded ordinary input; `projection(descriptor, cap)` derives a
finite_universal_subset_projection_v1 certificate (ground, arity,
assignments_total, visited, evaluated, complete, minimal conflict masks
and violating ordered assignments, fixed cardinality or null, encoded
projected_term). `projected_term(cert)` returns the original outer
objective with a reified universally quantified conflict predicate;
`relation_term(cert)` returns an ordinary quantified equivalence
or implication. `check_projection(cert, reproduce=True)` checks
witnesses/context and by default repeats complete traversal;
non-reproducing checks cannot authenticate completeness metadata.
`solve(cert, node_cap, count_cap, restarts, seed)` returns checked
construction, search accounting, lower/upper, status exact or
bounded_unresolved. `verify_result(cert,result)` always regenerates
projection and search. No integration into the default runner or
primitive proof kernel. Unsupported inputs raise projection.Unsupported.

## V140 explicit compositional experiment API

`psolve.composition.shape(term, parameters, assignment_cap)` admits a
static finite subset problem and leading universal ranges, records
assignment-local membership dependencies. `recipes()` enumerates
limited supplied grammar; `synthesize(training_shapes)` uses literal
feasibility truth tables plus ordinary finite minimum/witness.
`recipe_terms(shape, recipe)` returns ordinary collection, image,
reduction and reified problem terms, no custom opcode.
`exact_profile(shape, recipe)` records term/value stages;
`verify_profile(record)` checks exact enumeration, image/containment
coverage, quantifier-duality and representative original instances.
`local_terms(shape, local_cap)` returns ordinary nested signed-pattern
image and predicate, `local_certificate(...)` materializes,
`local_check(cert)` checks independent local enumeration and
instances. `positive_supports(shape,cert)` is an adapter for an
already-verified certificate, returns None for signed constraints.
`backend(shape,supports,...) ` reuses V139 bound/count search only for
admitted cardinal objective and nonempty all-positive supports;
checks original witness. Caller must verify certificate/support context
before trusting result, ordinary signed/noncardinality terms remain
available. `relation(source,new)` forms ordinary equivalence query.
Evidence includes complete finite semantic replay and existing
conditional instance derivations, not a primitive logic proof of
general set-equivalence theorem. Default solver unchanged.

## V141 explicit typed composition agenda API

`psolve.compose_agenda.context(term, parameters, cap)` provides finite
independent universal or ambient/selected-axis input roles. `search(
contexts,max_cost,register_cap,trial_cap,agenda_cap)` explores typed
term-construction action registers, semantic family/goal quotient
and ordinary minimum/witness. `distill(ctx, expression)` slices
reachable DAG into content-named roots/code/result; `execute(ctx,
program)` checks types, earlier links, content identity and exact
roundtrip and returns expression and generated predicate. `certificate(
ctx,program)` computes independently checked literal source family,
materialized candidate family, normalized nested quantifier signature,
ordinary forward/backward inclusion obligations and reified original
problem. `verify(cert)` independently reconstructs certificate
against its source. `transport_obligation(A,B,outer,inner)` expresses
generic direction of finite nested quantifier row transport.
`optimize(ctx,cert,...)` reuses V139 search for cardinal maximum/count
positive conflict or min cardinal coverage by complement; caller
must verify certificate/source context before claiming transported
bound. Other objectives/shape signatures abstain or ordinary
evaluation remains possible. No new term operator or primitive logical
kernel step. Scope and search corpus are explicit, no global
self-hosted correctness claim.

### V142 opt-in budget / naming
`psolve.budget_naming.Agenda(contexts, registry, max_cost=12, ...)`
retains an in-memory cost queue; `advance(depth, trial_cap, deadline_ns)`
takes cumulative trial allowance and an absolute monotonic nanosecond
deadline. Inspect reason, queue, next_cost, surface and expanded
expressions. A depth cutoff is resumable within the originally retained
ceiling; a register/agenda cutoff is not a completeness result.
`Registry.program(context, surface_expression)` type-checks and expands
named calls to a normal V141 distilled program. Use `A.certificate` and
`A.verify` for every promoted context. `CheckedStore.optimize` reuses
only exact local checked evidence. No new ordinary T encoding syntax.

### V143 opt-in symbolic controller
`psolve.symbolic_control.Hierarchy(base, definitions)` adds typed
content-addressed definitions with calls to earlier names; call
`program(context, surface_expr)` for ordinary primitive expansion.
`LivePortfolio(contexts, arm_factories, limits, policy)` retains
independent V142 agendas and exact task-local checked candidates.
`advance(cumulative_cap, deadline=None, force=False)` returns a
cutoff/pause reason; larger allowance plus force resumes on the
same state. Each choice record is ordinary encoded min/witness,
replay with `verify_decision`. No new T syntax.

### V144 opt-in name acquisition
`psolve.name_acquisition.features(contexts)` returns structural
signature, arity and fixed operator presence vector; mixed cohort
features aggregate to -1. `simulate` uses recorded independent
lane prefixes, `calibrate` selects feature distance and activation
fee by ordinary finite minimum over leave-one-out outcomes.
`purchase` selects an available primitive-containing portfolio,
with exact ordinary min/witness replay by `verify_purchase`.
The chosen lanes use unchanged `LivePortfolio` and checked proof
admission. No new T syntax or primitive operation.

## V145 optional controls

No changes to encoding grammar. `proof_activation.extremal(cert)`
independently verifies an admitted transport certificate, returns
ordinary encoded frontier query, equivalent row-family transport and
counts. `DelayedPortfolio` probes with `advance`, then `decide()` once
and continues the same retained portfolio. `decide(control=True)`
is the matched delayed-name comparator. `VerifiedMaximumSession(cert)`
replays the proof and retains the generic cardinality search;
`advance(cumulative_node_cap, deadline_ns=None)` returns the same
result shape as existing optimiser. The optional deadline is monotonic
nanoseconds and checked between node expansions (not setup/witness
verification). Count/general objectives unsupported. Do not mutate
session internals; in-memory research API, no portable serialisation.

## V146 optional task interface

`task_population.descriptor(kind,goal,env,options,deps,locks,depth)`
returns an immutable portable tuple, goal encoded as structural data.
`Population(handlers,...).submit(descriptor)` returns content ID;
`snapshot()` returns finite ordinary task relation; `ready_query(scope)`
and `choice_query(scope)` are ordinary terms over _population.
`advance(cumulative_transition_ceiling, scope=None)` resumes actual
state; dependencies require completed records. `term` tasks may bind
predecessor public result via input_names, and with emit=True return
a finite collection of descriptors for atomic admission. `represent`
has explicit goal/parameters/arms/limit; `proof` and `optimize` depend
on checked certificate producer, latter has limit and quantum.
`batch_problem(ready_rows)` constructs an ordinary maximum source;
run it using same handlers, then `apply_batch(rows, optimize_task_id)`
checks certificate/witness/snapshot and advances selected tasks serially.
Finite trusted T tasks only; no stable serialization of live
continuations. See workflow and live diagnostics for runnable examples.

## V147 optional lane task control

`LanePopulation(contexts, arms, limits, library, mode)` constructs
retained lane tasks and a Q.Population. `advance(cumulative_trials,
force=False)` continues old exact slice semantics. `rows()` exposes
actual context/arm descriptors and portable state projection. Control
task queries `allocation_query`, `obligation_query` are ordinary T;
transport descriptor content binds the exact cohort and expanded
program. `FusedLanePopulation` uses `rejected_prefix_query` with
explicit fusion_window and validates cached-negative grant.
Optional shared=(cap,pop) makes a disjoint cohort control scope
within the same fixed runtime; overlapping lane ownership rejected.
No changes to problem encodings, live task state must not be mutated
externally, no cross-process checkpoint.

## V148 optional task-level names
`task_names.synthesize(samples,validation,cost_cap,trial_cap)`
accepts examples (request relation, known outcome relation, Boolean
flag, output relation). `make_name(expr,support)` stores a typed
content-addressed template; `Names.expand` validates and expands
typed arguments; `named_query` yields an ordinary T.named term.
`LearnedLanePopulation(contexts,arms,limits,library,mode,name)`
uses that term for guarded V147 cached-negative fusion. Read-only
name record; no modification of old grammar or default engine.

## V149 optional objective mining and cost admission
`task_opportunities.slices` aligns atomic lane projection and request
ledgers; `observations` and `emitted_frames` produce normalized finite
request/fact/label frames. `classes` derives candidate labelled
relations; `disjoint_savings` estimates nonoverlapping event savings
for the existing negative-prefix adapter only. `query` uses an
ordinary named expansion or the already available elementary
relational operation. `EconomicLanePopulation(..., policy,
fallback_name)` uses frozen policy plus checked lookahead to decide
whether to invoke V148; exact guard is unchanged. Test-only
`v149_diagnostics.symbolic_policy` checks objective selection on
actual ordinary term tasks; no new T syntax.

## V150 optional shared exact evidence
`WorkEvidence(cap,reuse)`: bind(scope,kind,immutable_binding,operation)
then evaluate(scope,kind,args,role) returns frozen exact record
(request, identity, value). Typed portable wire keys separate bool/int
and distinct scopes. snapshot/cost_rows are ordinary relations;
work_query() ordinary T summarises computation/hit/unretained counts.
`SharedLanePopulation(...,policy,fallback_name)` uses same V149
gates and V148 named query, sharing typed/primitive/descriptor work;
the independent full guard rebinds current live proof facts.
Set evidence_reuse=False for recomputation ablation. A cold inactive
population may start fallback_name=None; activate(policy) requires
a validated named query and completed slices, preserving continuation.

## V151 optional structural identity
`structural_identity.Arena(cap).intern(value)` returns a local exact
reference; `resolve(ref)` checks arena membership and returns immutable
canonical data. Input types are None, exact bool/int/str, Fraction, tuple,
frozenset. Use normal portable encoded values for term/descriptor data.
`reference_evidence.ReferenceEvidence` retains the V150 bind/evaluate/
snapshot interface and adds references(scope,kind,tuple_of_refs,role).
At arena capacity evaluate falls back to the existing exact typed-wire
store. `StructuralPopulation(..., policy, fallback_name)` is an opt-in
lane adapter using the same whole-grant guard; carry_refs=False is the
reinterning ablation, arena_cap=0 tests typed-wire fallback. No T syntax
change. Local slot IDs never appear in portable task or evidence rows.

## V152 optional reference population
`compositional_objects.Objects.compose(tuple|frozenset, refs)` creates
an exact local parent, `children(ref)` exposes immediate refs,
`encoding(ref)` returns exact original portable bytes, `identity(ref)`
the original SHA256. Each token is checked in its own arena.
`ReferencePopulation` accepts normal Q descriptors and
`submit_ref(ref)`; `project(ids)` produces the usual current portable
relation. `template(kind,goal,options,deps,locks,depth)` returns a
fixed-field template (None when unretainable); `bind(template,env)`
composes the ordinary descriptor, then normal submit admits it.
`reference_lane_population.Population` is opt-in, with task_share_rows,
task_cache_validation, task_object_cap, task_alias_cap, task_wire_cap,
and optional task_templates=True; default ordinary Q behavior unchanged.
No syntax change to T.

## V153 optional shared evaluator
`shared_evaluator.Evaluator(mode='shared',syntax_cap=32768,value_cap=65536,
memo_cap=32768,plan_cap=2048,min_nodes=5)` evaluates ordinary T terms
via evaluate(term,env) or evaluate_wire(portable_goal,env).
Modes shared/plan/root/recompute/all/coarse/coarse_plan; plan and
coarse_plan restrict portable result reuse to current invocation,
root retains only whole-term results across calls. Unsupported data
and cap fallback use original T.fast. ObservedValues keys are local
order-sensitive evaluation keys, never portable task identities.
`evaluator_population.runtime(limits,library,evaluator_mode=...,evaluate_ready=...)`
uses same generic symbolic task descriptors, and optional actual
readiness/choice queries. `evaluator_lane_population.Population` uses
same V152 task template flags and eval_mode/eval_ready/eval_limits.
No T syntax change and no extra mathematical primitive.

## V154 opt-in region learning

Use `region_learning.Profile` to collect bounded actual observations;
`rows,catalog=profile.evidence()`; `names,decision=select(rows,catalog)`.
The decision contains portable rows, conflict pairs, full name catalog,
selected names, symbolic query, two actual events and timing.
`Selected(names)` replays exact names with a fresh value cache.
`Adaptive(warmup=24,capacity=4)` exposes evaluate/evaluate_wire/report.
`region_population.runtime(limits,library,learn_limits=...)` keeps
ordinary task APIs; `region_population.Population` is opt-in lane adapter.
Replay the frozen meta evidence with v154_experiment.replay_decision.
No new term syntax. Re-evaluating CPU samples need not yield identical
names; replay recorded evidence for deterministic selection.

## V155 opt-in checked factorization

`dependency_factorization.discover(term)` returns (certificate,evidence)
or (None,None). `check(cert)` verifies exact source reconstruction;
`replay(cert,evidence)` replays the finite ordinary cover.
`factor_learning.Profile` records checked projected-key observations;
`Adaptive` has the V154 prefix/selection interface.
`factor_learning.replay(report)` returns exact selected names and factor
certificates; `Selected(names,certificates)` starts fresh deployment
without training values. `factor_population.runtime` and lane
`Population` are opt-in existing task interfaces. No added T syntax.
