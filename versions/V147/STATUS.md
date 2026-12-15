# V147 · Individual lane/transport tasks and symbolic cached-request fusion

15 December 2026. Standalone from V146. Opt-in research path.
Previous status: runs/v147_development/V146_STATUS.md. No new elementary
T operation, proof rule, representation action, name or optimiser.
Original term grammar, kernel, Agenda, Lane, old allocation, naming
registries, V145 and V146 implementation modules are unchanged.

## Architecture

- `psolve/lane_tasks.py` splits the former monolithic representation
  portfolio's lane slice into a retained B.Agenda lane task, independently
  executable transport proof tasks, and lane integration transitions.
  A lane exposes phase, availability, actual cumulative trials, last
  improvement, queue, checked score and exact requested proof descriptor
  as ordinary portable data in the V146 task population. No new
  mathematical search heuristic; old sorted candidate/transport checks
  and tie order retained. The partial search phase exposes a request;
  no next allocation occurs until the slice is integrated. Old
  incumbent only updated from independently constructed/replayed
  certificate for every cohort context. Rejected evidence recorded,
  not interpreted as a proof that the mathematical problem is infeasible.
- A transport descriptor contains exact ordered context goals and
  integer environments, expanded primitive program and depth. Two
  legally typed named/primitive surfaces that expand to the same
  primitive program in the same cohort map to identical proof IDs.
  `registry.program` and A.distill agreement checked for every
  request; A.certificate and A.verify are actual tasks, not logged
  simulations. Task result is completed checked disposition (all
  certs, or explicit rejections); repeated requests share the record
  including negatives. Structural identity is not arbitrary semantic
  equivalence. Exact context and runtime configuration scope required.
- A normal T image over checking lane rows emits the demanded proof
  descriptors through the V146 term capability. Search/commit grants
  validated against the actual retained task; no unauthenticated
  certificate/result injection through the grant interface. Population
  is trusted in-memory research state, not a security boundary.
- Allocation is a normal T term task over scoped lane snapshot and
  full-slice history: derive available, trials, lag, gain, queue,
  checked incumbent existence and stale count; ordinary finite
  min over lane actions and pause. Explicit prior RR/adaptive policy
  re-expressed, not newly learned. Full slice (not proof/term control
  ticks) determines lag/stale. Actual decision is computed from the
  task relation, independently compared with old M.LivePortfolio full
  decision records in experiment. A lane record's work counts phase
  transitions, not trials; actual construction work in its projection.
  Separate counts for context certificate tasks, term/control calls,
  transitions, CPU. No uniform trial-to-time cost identity.
- Split scope controller retains actual individual agendas and can
  resume at arbitrary cumulative trial cap, including partial quantum.
  Same shared ledger identity as legacy within a cohort; after proving
  candidates, commit synchronously to preserve old slice behaviour.
  Inner elementary agenda register actions still not tasks. Independent
  controller scopes can share one actual Q.Population; overlapping
  mutable lane ownership rejected. No learned general scheduler yet.

## Frozen primary matched experiment

Four new source families (each 2 parameter instances), prior names
unchanged; three modes: primitive-only, RR, adaptive. Before
implementation froze fixture, new encodings and prior hierarchy.
Quantum 128, shared first cap 769 (deliberate partial quantum),
normal cap 2305 with prior pause (may stop earlier), then force
cumulative 4097 on retained state. All 12 matched fresh legacy
portfolios at all three checkpoints: exact steps, allocated lanes,
best scores, proof/program ledger, work, reason and full decision
projection/selection/stale/metric. Rechecked literal projected
objectives and generic optimiser bounds where admitted. Exists
family generic backend abstains. No predicted or target program
or family supplied. Initial smoke cover_mirror primitive recorded
same frozen settings, no tuning. Source context replay itself costs
extra; timing descriptive only.

| Cohort | Primitive normal pause trials / rows | RR pause | Adaptive pause | All final rows after forced extension |
|---|---|---|---|---:|
| triple_offset | 1281 / 20 | 2049 / 10 | 1921 / 10 | 10 |
| cover_mirror | 1025 / 7 | 1025 / 7 | 1025 / 7 | 7 |
| exclude_residue | 1281 / 2 | 2177 / 2 | 2049 / 2 | 2 |
| mixed_quad_shift | 1281 / 12 | 2049 / 8 | 1921 / 8 | 8 |

Final score triple 10/20/10, quad 8/16/10, coverage 7/13/4,
exclusion 2/0/8 for each mode. Forced primitive-only again reaches
the same compressed form. First checkpoint at final score:
triple primitive 1665, RR 1025, adaptive 897; quad primitive 1921,
RR 1025, adaptive 897. This is allocated trial-to-checkpoint,
not CPU latency. Hierarchical name usable, not necessary. RR and
adaptive pause after quality achieved; all named portfolios reach
4097 forced cap. Primitive cover/exclusion exhaust at 1252/1432.

| Mode | Total normal trials | Total extended trials | Unique proof task IDs | Reuses | Graph CPU s | Legacy CPU s |
|---|---:|---:|---:|---:|---:|---:|
| primitive | 4868 | 10878 | 22 | 111 | 62.444 | 59.071 |
| RR | 7300 | 16388 | 32 | 318 | 73.592 | 65.428 |
| adaptive | 6916 | 16388 | 33 | 326 | 71.686 | 63.078 |

Across 12 independent sessions, 87 unique checked program proof tasks,
174 context-level checks, 755 repeated requests (including cached
negative outcomes), 4 reuses with different typed named/primitive
surface expression. 2501 task transitions. Same paid proof count as
legacy checked cache; task reification does not itself reduce
mathematical work. Graph CPU overhead observed relative to legacy;
especially exclusion with many repeated rejected requests. Old checks
already cached, no claim of 755 additional proofs saved versus legacy.
All 12 deterministically replayed task events and full records; fresh
legacy baseline comparison once, exact recorded control on replay.

## Post-primary symbolic cached request fusion

Separately hash-frozen before extension; all four RR cohorts, same
three phase ceilings and policy (no tuning). New module
`psolve/lane_task_fusion.py` makes queued requests and completed
outcomes a finite relation. Ordinary minimum/setof returns contiguous
prefix of already-completed exact negative requests, stopping before
first unknown or positive; max window 32. Independent literal prefix
check. Explicit validated integration grant consumes those cached
results in one transition, not repeating candidate emission/proof
dispatch. Every request still validates typed surface/program and
exact context descriptor. Does not infer new rejection or prove
mathematical non-equivalence; reject-only reuse in same admitted
transport procedure. All request logs, old slice steps, proofs,
results, decisions and scores/phase stops equal atomic controls.

| RR cohort | Grouped prefixes | Cached requests grouped | Atomic transitions | Fused transitions | Atomic CPU s | Fused CPU s |
|---|---:|---:|---:|---:|---:|---:|
| cover_mirror | 0 | 0 | 76 | 76 | 12.458 | 12.396 |
| exclude_residue | 37 | 307 | 758 | 198 | 17.135 | 12.031 |
| mixed_quad_shift | 0 | 0 | 84 | 84 | 27.107 | 27.382 |
| triple_offset | 0 | 0 | 84 | 84 | 16.892 | 17.210 |

Exclusion: 73.9% fewer dispatch transitions, 29.8% less measured
graph CPU, same 4097 trials, 25 proof task IDs and 308 total reuses
(one positive not grouped). Fused CPU still above old monolithic
9.434 s; no general speedup claim. Zero false fusion in other
cohorts, normal timing variation. Symbolic relation query is a
general reusable composition over exact requests/completed outcomes;
the fast-path gate and 32 window supplied by us, not autonomous
discovery of task templates or task-level name learning. No new
primitive. Complete deterministic replay including fused events.

## Shared task population extension

Separately frozen cover_mirror and exclude_residue RR, first 769
and normal 2305 phases only; distinct cohort claims, same actual
Population/handlers. Ordinary term minimum over active scopes by
(spent, scope index); each scope's existing symbolic allocation task
selects lane. 29 scope choices, 258 actual task records; scope
controller interleaves full slices. Both exact old per-scope trace
prefixes, proof requests and scores even though different scopes'
proof/term/lane tasks are interspersed. Scope results at normal
pause: cover 1025 and exclusion 2177 as before. Shared state not
a performance comparison or real parallelism. Exact replay.

## Gaps and next direction

Reification exposes real lane computation and transport obligations,
not every individual Agenda operation, and synchronous slice commit
preserves old semantics. Do not claim free-running asynchronous
proof optimisation or automatic task-level semantic equivalence.
Proof identity canonical only via independently verified name
expansion and same cohort; different expanded programs cannot reuse
without suitable proof. Exact completed negative records mean
rejected by existing verifier, not proof of logical impossibility.
Controller policy is explicit, not discovered. Fusion uses ordinary
queries but manually chosen generic template; no learned task name
or universal optimisation theorem. Multiple scopes run serially,
separate resource units. Caps bound host transitions/population/depth
and actual paid construction search; no untrusted-term sandbox or
portable live frontier persistence. Next: expose reusable task
compositions as data that the engine can compare, discover and
name from traces; try learned cost/benefit of compositions on fresh
held-out populations, including no-payoff controls. Keep exact
independent evidence and fair matched computational allowance.
Original default path unchanged.

## Validation

`PYTHONPATH=.:tests python -m unittest discover -s tests`.
`PYTHONPATH=.:tests python tests/v147_experiment.py GROUP MODE --replay`
for all twelve, `tests/v147_fusion.py GROUP --replay` for four
round-robin groups, `tests/v147_shared.py --replay`. New tests include
partial grants, required/bounded grant, scope identity, actual
proof task/reuse, negative prefix stopping at unknown/positive,
pause/force query and actual different surface -> identical proof
task ID with certificate parity. All inherited history retained,
not every historical expensive experiment rerun.

All twelve primary, four fusion, and shared-scope deterministic
replays passed. Full source-tree test suite: 358 passing (7 new).
All inherited source files and historical run artifacts match hashes
except six documentation files updated for V147.
