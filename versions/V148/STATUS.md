# V148 · Discovering named compositions of actual task traces

15 December 2026. Standalone opt-in research path from V147.
Previous status: runs/v148_development/V147_STATUS.md. Original engine,
term grammar, proof kernel, prior search, allocation, naming, task
population and fusion modules unchanged.

## Method

Freeze the task-relational search alphabet, caps, source observations,
fresh family encodings, and controls (evaluation_freeze.txt). Learn
from 12 **atomic** V147 portfolios, not the manual fusion outcomes.
Align every checking transition with its exact transport request ID,
snapshot outcomes known before each request, observe the consecutive
already-completed run matching either Boolean disposition. Normalize
task IDs consistently within each window; retain order. Scope is
finite ordered requests, unique positions, functional known outcomes.

Typed grammar `psolve/task_names.py` enumerates compositions of ten
relational operations using existing elementary T expressions (joins,
difference, intersection, ordered quantifier predicates and extrema).
No prefix operation in alphabet. Manually specified observational
objective and relational grammar; not arbitrary semantic task discovery.
Uses cost-ordered finite sample observational quotient, existing A.op_cost,
M.nodes, M.compress, M.replace_args; separate typed task name registry.
Final name validated on all observations, stored with exact expansion
and frozen before testing fresh cohorts.

- 1,684 raw examples (36 triple_offset, 14 cover_mirror, 1,600
  exclude_residue, 34 mixed_quad_shift); 352 distinct; 96 stratified
  samples for synthesis; complete validation on 352 distinct.
- 1,285 candidate trials, 123,072 ordinary operation evaluations on the
  search samples, 1,045 observational duplicates, 194,505 offered
  expressions (generation/memory not counted as trials), cost 3.
  First sample match validated completely.
- Extraction CPU 2.352 s; search CPU 1.817 s, plus naming/validation
  and recording overhead. Acquisition time is not free runtime speedup.
- Named task_fragment_9670e443d9f2db5ad13d:
  before_all(requests, difference(requests, join_value(requests, known, flag))).
  Its three arguments are typed holes, no problem ID or fixed flag.
- Exact training replay (including candidate trial counts and name).
- On 764 independent abstract small cases, both flags, sparse positions,
  repeated request keys, missing outcomes, and unrelated facts:
  all exact; 254 nonempty. Independent ordered-loop expected value.
- On a live V146 generic term population, orders containing completed,
  failed and pending tasks: selected two completed tasks for True and
  two failed tasks for False, stopping at pending task; named query
  result used to select dependencies for a downstream term yielding 8.
  The query's False here means failed task, not a semantic proof of
  impossibility. No arbitrary failed-task batch dispatch.
  Exact diagnostic replay.

## Runtime control

`psolve/learned_task_fusion.py`: once the first current candidate has
a completed checked rejection, name executes in ordinary term-task
environment (requests, known, False). Independently compare exact
ordered result with literal cached negative run; mismatches fall back
to atomic checking. Existing FusionCapabilities validates the whole
grant against actual proof identity, expanded program and checked
negative results before mutating lane. Positive, unknown or
non-improving candidates never batched by new controller. No new
mathematical elementary action, certificate, inference or scoring rule.
The prefilter, window, and commit adapter remain manually written.

Primary fixed held-out groups (sizes 6/7) compare atomic (also exact
legacy parity), manual and learned (same original allocation decisions,
search steps, all requests including reuse, certificates, score and
verified mathematical values). Trial horizons 769/2305/3073 with
retained pause and forced continuation. All four fresh groups:
no cached-negative fusion opportunity. This is a real null result,
not evidence of acceleration on unseen problem families.

| Group | Unique proof tasks | Reuses | Atomic/manual/learned transitions |
|---|---:|---:|---:|
| exclude_window | 1 | 2 | 62/62/62 |
| exclude_shift | 3 | 2 | 64/64/64 |
| cover_shell | 1 | 2 | 58/58/58 |
| triple_gap | 4 | 4 | 71/71/71 |

A separate **post-primary** diagnostic frozen in extension_freeze.txt
tests the same exclusion family at new sizes 8/9 and the training
cohort sizes 6/7 as an in-domain positive control. Frozen name is not
retuned. Also replace the query with a deliberately empty proposal on
the training domain to test exact guarded fallback. The original
V147 matched atomic/manual controls on the old sizes are reused
(explicitly non-independent acquisition domain, not held-out).

| Diagnostic | Trials | Atomic/manual/learned transitions | Atomic/manual/learned graph CPU (s) |
|---|---:|---:|---:|
| Old sizes 6/7 | 4097 | 758/198/198 | 17.135/12.031/12.191 |
| New sizes 8/9 | 4097 | 758/198/198 | 21.463/16.192/15.510 |

Each fused run handled 307 cache requests in 37 groups, with no
learned-query guard mismatches, 25 unique proofs and 308 total
reuses unchanged. Old domain wrong-proposal ablation: all 307
proposals rejected by comparison; 842 transitions (vs atomic 758),
20.864 graph CPU s, exact proof, scores, decisions and outputs.
Size transfer is *within family* with identical control shape;
not independent evidence of cross-family speedup. Legacy CPU
14.140 s on new-size cohort, so learned graph still above legacy.
No speedup guarantee; single process CPU observations under load,
not statistical benchmark. Reuse alone saves 560 / 758 transitions
(73.88%) on the useful cohort, CPU change 27.73% from atomic on
new sizes. Extraction + acquisition add ~4.17 CPU s; do not claim
net benefit from counting only runtime.

## Validation and next step

362 tests passed in the source tree (4 new). All inherited source
and historical trace files match V147 SHA256 except the six
updated documentation files. Four primary groups x three runs
all replay exactly, both train and standalone diagnostic replay exact.
See raw JSON and logs in runs/v148_development. New tests verify
typed name identity/expansion, invalid names, all abstract orders,
and live term population transfer. Do not conflate deterministic
replay with independent statistical validation.

Next: derive a pool of potential task-level learning objectives
from population event/work ledgers, e.g. repeated dependency
frontiers, duplicate emitted obligations, completion barriers,
independent ready scopes. Let the engine rank/name candidate
compositions by verified savings *minus* acquisition and queries,
including abstaining when opportunity is absent. Test fresh
families, forced wider horizons, and controls. Keep independently
verified commits and no special-purpose math operation. Avoid
overfitting to the strong exclusion family.

Learned extension execution replayed exactly for both size cohorts.
The deliberately wrong proposal is a separate negative control; its
initial execution passed exact comparison against atomic trace.
