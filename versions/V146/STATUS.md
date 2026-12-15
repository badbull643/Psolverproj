# V146 · Symbolic task objects and a retained task population

15 December 2026. Opt-in research path. Previous status in
runs/v146_development/V145_STATUS.md. Original term grammar, evaluator,
kernel, proof rules, typed construction actions, previous naming,
portfolio allocation and optimisers unchanged. No new mathematical
primitive. New bounded task dispatch interface is explicit host
infrastructure, not a discovered mathematical operation.

## Architecture

- `psolve/task_population.py`: task descriptor is a portable T value:
  (capability, encoded goal tree, exact parameter bindings, options,
  dependency IDs, exclusive claims, depth). Content identity is exact
  structural request equality within one runtime with fixed handler
  configuration. No semantic equivalence claim or cross-runtime cache.
  Status, spent work, age/order, public result/evidence reference, and
  descriptor are stored as finite relation rows. Full result certificates
  and live continuations remain attached to the corresponding record.
  AST encoded structurally as nested tuples, not an opaque Python callable.
- Readiness is ordinary setof over the population, with forall input IDs
  and exists completed dependency row. Fixed fair-ish lexicographic
  minimum (last dispatch, insertion order, ID) over ready rows, with
  ordinary existential witness and an independent literal comparison.
  Scope restricts which tasks may be dispatched. Dependency results are
  immutable by API convention; completed task requests can share them.
  A task can read a predecessor's public portable result through a
  named ordinary parameter. Pending tasks with failed dependencies
  remain unresolved at quiescence, never silently completed.
- Generic term capability evaluates trusted finite ordinary T queries.
  An image over a source relation may return new *task descriptors*
  rather than numerical answers. Atomic admission validates an entire
  emitted collection, registered kind, identity, existing dependencies,
  result schema, object/depth caps; emissions must increase depth.
  No forward dependencies/cycles because dependencies must already
  exist (or be earlier in the same atomic submission). Failed emission
  cannot partially install children. Transition cap is cumulative;
  retained search object survives dispatch pauses. Resource consumption
  counted separately by kind (trials, nodes, proof checks, term calls),
  plus CPU for handlers and full run.
- `psolve/task_capabilities.py` wraps existing T evaluator,
  M.LivePortfolio, G.extremal and O.VerifiedMaximumSession with one
  common step/result interface. Existing proof and optimise checks
  remain authoritative. Unsupported objectives abstain (runtime status
  failed with unsupported reason, not an infeasibility claim).
  Existing representation portfolio/lanes still internally use V143
  pause/control; they are not individually reified tasks yet.
- Self-application: from actual ready rows, construct a **normal T
  maximum subset** goal over (task ID, exclusive-resource claims).
  Conflict predicate is ordinary exists over static resource universe
  and membership in both tasks' claims; no precomputed conflict support
  family or expected answer supplied. Submit through the *same*
  representation/proof/optimise adapters. Apply the completed checked
  scheduling result only to the same scoped ready snapshot. Replay
  transport, check original witness, membership, cardinality and
  disjoint claims independently. Serial one-step dispatch, not real
  concurrent execution. Meta processing uses the same fixed bounded
  dispatcher on a restricted scope, not recursive meta scheduling.

## Frozen evaluation

Before implementation frozen tests/fixtures/v146_tasks.json, three new
source encodings and prior hierarchy. Two modes: independent primitive
lane and primitive/intermediate/hierarchical RR, same 128 quantum and
V143 pause, representation cap 2304, meta cap 1152, solve ceiling 3000
with quantum 300. Zero new trained names. Five source instances each
mode and four generated scheduling populations each mode. A direct
old LivePortfolio call at identical settings verifies full traces,
candidate, ledger, decisions, stop and paid work; independent
G.extremal replay verifies diagnostic; old A.optimize at actual node
cap compares complete result dictionary; literal finite source and
projected objective compared. Literal ready selection control matches
all external task event traces. Two initial smoke runs (recorded logs,
same fixture/settings); no tuning after them. Timing not an exact
replay field or statistically robust comparison.

| Instance | Primitive trials | RR trials | Primitive score | RR score | Objective |
|---|---:|---:|---|---|---:|
| offset_triples N6 | 2048 | 2176 | 4/8/9 | 4/8/10 | 4 |
| offset_triples N7 | 2048 | 2176 | 6/12/9 | 6/12/10 | 4 |
| cover_double N6 | 1408 | 1280 | 4/7/7 | 4/7/7 | 3 |
| cover_double N7 | 922 | 1152 | 7/13/4 | 7/13/4 | 5 |
| exists_gap N6 | 906 | 1152 | 4/6/6 | 4/6/6 | 5 (backend abstains) |
| Total | 7332 | 7936 | | | |

All ten graph/direct representations and diagnostic proof records
match exactly. Eight compatible cardinality optimisations match old
one-shot output including witness and frontier counts; exists_gap
both modes independently checked projected value but generic max/min
adapter abstains. All ten graph runs interrupt at 3 transitions and
resume identical retained object. Each has 3 duplicate submissions
(one representation, proof, optimisation request) from an identical
second client; all 30 reuse existing records, not duplicated work.
Ten dependent ordinary term tasks consume proof projection data to
compute candidate/frontier row difference without a special handler.

CPU totals (seconds; graph includes control + submission and handlers,
direct includes independent baseline checks/literal validation, not
a matched pure overhead comparator):
external primitive graph 14.960 (handlers 14.814), direct validation
13.543; RR graph 10.891 (handlers 10.755), direct validation 10.666.
Graph minus handler CPU about 0.28s across ten runs; no speedup claim.
Raw trial/node/proof/term counts are not interchangeable work units.

## Existing engine solves its own work allocation

An ordinary image query generates task descriptors from the frozen
resource claim relation, each term task is a real computation
i*i+1. New scheduling source generated from its actual ready snapshot,
using compact projection of task ID/claims, not a hand-supplied
conflict list. Both primitive and hierarchical portfolios produce
verified exact maximum compatible batch on all four resource families.

| Population | Ready | Optimal dispatched | Actual greedy | Primitive trials | RR trials |
|---|---:|---:|---:|---:|---:|
| resource_cycle | 7 | 3 | 3 | 1152 | 1152 |
| resource_star | 7 | 6 | 6 | 1152 | 1152 |
| resource_overlap | 9 | 4 | 4 | 1152 | 1152 |
| resource_disjoint | 6 | 6 | 6 | 530 | 1152 |
| Total | 29 | 19 | 19 | 3986 | 4608 |

All eight matched direct checked results, original source literal
optimum, and applied the actual verified witness to the ready scope,
then completed remaining tasks. Existing hierarchical names available
but final best surface in all eight scheduling runs uses primitive
operations only (no naming advantage shown). At the actual submitted
order greedy matches exact on every case. This is a self-application
capability result, not improved scheduling efficiency. Graph CPU
7.552/4.644 s primitive/RR (includes emitter, meta process; excludes
subsequent dispatch/validation), direct validation 6.849/4.593s.
Additional all-order diagnostic enumerates every permutation of each
fixed ready population (not selected adversarial examples). Star:
720/5040 greedy orders return 1 rather than 6; overlap:
290752/362880 return 3 rather than 4. Cycle and disjoint always optimal.
No claim a costly meta solve is worthwhile for these tiny batches.

## Post-primary live and symbolic workflow extensions

Separately hash-frozen after primary outcomes, before each extension.

1. Live extension: five actual representation tasks (offset_triples
   N6 primitive and hierarchical, cover_double N6/N7 primitive,
   exists_gap N6 primitive), explicit family-exclusive claims. An
   ordinary task computes the ready relation from a snapshot; another
   ordinary task consumes that output and counts five. Existing
   engine discovers and proves a maximum compatible batch of 3.
   Apply it to the actual live representation objects: selected
   tasks advance exactly 128 trials, unselected remain at 0. Continue
   all five retained tasks; exact equality of complete results to
   previously frozen direct runs. Paid primary representation
   trials 7460, meta trials 1152, one meta proof, no expanded generic
   meta node (greedy bound exact). Real engine work dispatched, but
   resource claims are an explicit harness constraint, not discovered
   concurrency restrictions. Meta work is extra overhead.
2. Dynamic workflow extension: ordinary image emits FOUR representation
   descriptors from a relation of three external goals and one actual
   resource-overlap scheduling goal. No static add_process helper in
   this diagnostic. Once these tasks complete, ordinary setof selects
   completed representation task rows; ordinary tuples pairs them with
   two templates; ordinary image emits EIGHT new dependent proof and
   optimise tasks using their actual IDs. No per-goal Python branching
   or new capability handler. Same query works on external and meta
   tasks. All exact representation, proof and optimise records match
   earlier direct controls (one unsupported exists goal abstention);
   apply the emitted meta result to four actual compatible ready tasks.
   66 total transitions, 5514 representation trials, 4 proof checks,
   4 optimisation nodes, 12 term calls. This is dynamic symbolic
   composition of existing capabilities, not autonomous discovery of
   which workflow templates are useful.

## Limits and next direction

Task descriptors are reified; inner search steps, control and naming
algorithms still retained host objects. No global semantic task
equivalence, learned task names, autonomous dependency discovery, or
discovered acquisition / meta recursion strategy. Batch maximises
number of disjoint ready tasks, not resource-weighted expected progress;
greedy control equal on actual order. Meta scheduling has overhead and
uses a fixed finite scope. No real parallel scheduling or cross-process
durable frontier serialization. Caps bound task depth/count/transition
and existing engine budgets; individual trusted finite T evaluation
and individual host capability step are not preemptible/sandboxed.
No general guarantee for arbitrary unbounded T queries. Do not treat
public/result mutation as supported; graph is not a security boundary.
Original default engine is untouched. Next priority: reify primitive
and named lane work, proof obligations/estimates as *individual* task
objects; learn or derive reusable task-level compositions from actual
work traces, then compare semantic-task reuse and marginal benefit at
equal paid work. The fixed templates must become data that can itself
be transformed, not a growing catalogue of bespoke scheduler rules.

## Validation/reproduction

`PYTHONPATH=.:tests python -m unittest discover -s tests` (351 tests);
`PYTHONPATH=.:tests python tests/v146_experiment.py external TAG MODE --replay`
and analogous `meta TAG MODE --replay` for all 18 primary runs (mode
primitive or hierarchical); `tests/v146_live.py --replay`,
`tests/v146_workflow.py --replay`, `tests/v146_order_diagnostic.py --replay`.
New unit coverage: portable descriptor, identity/params/claims,
composed inputs, atomic missing dependency rejection, bounded
emission and invalid emission, depth/object/transition limits,
batch stale snapshot/foreign or tampered proof rejection.
Old historical expensive runs preserved, not all rerun.

Every primary and extension deterministic replay passed. Full
source-tree suite 351 tests (including 9 new), and inherited source
and historical run hash comparison passed; only STATUS, THEORY,
GAP_AUDIT, HARDCODED, FORMAT_GUIDE_T and COST_THEOREM changed among
inherited source/docs/fixtures. Tests and complete traces preserved.
