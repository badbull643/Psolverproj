# V161 · Cost-aware self-application to evidence acquisition

15 December 2026. Opt-in continuation of V160 (V160_STATUS.md).
All inherited engine source, tests and historical records unchanged.
Adds psolve/costed_bounds.py, primary experiment, sensitivity controls and
nine regression tests. No new T opcode, proof rule, branch law, or task
kind; the V160 recursive_bound worker and verifier are reused.

## Mechanism

Actual action rows contain predicted marginal benefit, estimated paid work,
and predicted bound. Ordinary T integer arithmetic and minimum select the
best gain/cost score (with explicit deterministic tie-breaks); independent
literal scoring checks the result of each actual term task. Only checked
proofs can tighten bounds. Unknown local estimates come from feasible
greedy sizes adjusted by observed checked error within size bands.
Measured work of previous jobs informs later cost estimates. Neither
empirical prediction nor same-size name hints are proof authority.

A direct-search pilot is an actual retained existing proof worker. If
direct search is selected, the same frontier continues; if acquisition is
selected, pilot work is counted and the unused pending task is recorded as
deferred. A covered search may start anew; no general mid-frontier rebinding.
A recursive acquisition proposes a cover, acquires exact induced dependencies
within remaining budget, evaluates the checked cover outcome, and reranks.
Equivalent-strength alternative covers can reuse already checked dependencies.
Source-only probe actions rank cheap structural summaries and same-size
catalog hints before expensive literal restricted projections. Source
binding still independently rechecks exact induced relations. A single
explicitly budgeted cold-source exploratory probe permits starting without
a warm catalog; it assigns a hypothetical unit gain, not a proof.

Work proxy: 32 units per constructed/replayed branch node, 1 per generated/
replayed table entry, 1 per source discovery/recheck ordered assignment.
All these observed counters count against the cap, including discarded
pilot work. Reserve worst-case possible search replay before dispatch and
source rechecking before child acquisition. Actual work cannot exceed cap.
This is a supplied weighting, NOT calibrated time or a complete cost model:
greedy ranking, induced relation lookup, coverage arithmetic, compilation,
cache validation, control transitions and interpreter overhead are not
all charged, and fresh external independent verification is reported
separately. Expose raw counters and wall time. All mathematical inference
remains checked by V160. Cost policy can be wrong.

## Primary outcomes

Cold d4 from checked V156 projected original, no archived local proof:
- 512 generated and replayed table entries; 27-point proof exact 9 at
  75,910 nodes, then 81-point partial proof [18,27] at 12,000 nodes.
- Search construction 88,166 (includes 256 discarded direct pilot nodes);
  search replay 87,910. Proxy paid 5,635,456 vs V160 5,627,264 at its
  observed counters; a slight overhead on the successful structured case.
- Actual actions select small proof cover, repeated 27-point proof cover,
  then direct/covered continuation. No improvement in numerical bound.

Warm d5 using that same live catalog (no global projection):
- Selected a 9-point partition, then a 27-point partition, then deferred
  remaining probes. Rejected expensive 81-point route before projection.
- 196,830 discovery ordered assignments and 196,830 recheck ordered
  assignments (393,660 total; V160 1,987,983 + 1,987,983 = 3,975,966).
  Reduction 90.1%, same literal witness 37 and upper 81.
- No new table/search or search replay in live verifier. Exported DAG
  uses only 9/27 names, not redundant 81-point partial proof, so a fresh
  verifier replays 75,910 search nodes rather than V160 87,910.
- The arm's existing upper estimates were correct on this target; no
  guarantee for unknown source patterns. A genuinely stronger but
  unpredicted cover could be deferred. Cold source control dimension 2
  starts via one exploratory probe, obtains checked upper 6 at 178 units.

## Unrelated controls and limitations

| Problem | Original direct | V160 | V161 default |
|---|---|---|---|
| 60-point seeded random graph (same V160 seed) | [16,23] at 3000 nodes | [16,23], 3000 nodes, 28944 table entries | [16,23], same direct snapshot, no table entries |
| 55-point random graph seed 161 | [17,23] at 3000 nodes | not run | [17,23], same direct snapshot, no table entries |
| 35-point coupled seven-cycles | exact 15 at 31 nodes | exact 15 at 0 nodes, 152 table entries | exact 15 at 31 nodes, no tables |

Random controls use 192,000 weighted units (3000 construct + 3000 replay
nodes) and a separate 3000 branch cap. On old random control V160 observed
proxy 249,888, V161 192,000 (23.2% reduction); V160 run itself used a
branch-only budget and is NOT a matched hard-proxy comparator. V161 and
direct baseline share exact snapshots and construction+replay budget.
No exact optimum claimed for random graphs. Both witnesses rechecked.
Induced probing and policy costs extra relative to direct search; not a
universal wall-time speedup.

Negative/ablation: coupled cycles V160 weighted work 304; V161 default
pilot 128 solves it directly before asking about evidence, weighted work
1984. Four-node pilot selects one 128-entry table, 4 abandoned nodes,
weighted work 384; 16-node pilot 768. Conversely, four-node pilot on
unstructured graph chooses unnecessary 28 and 32-point subordinate
searches (still interval [16,23], 3000 total constructions and 2996 replay,
191872 proxy). 16 and 128-node pilots choose direct. Pilot size matters:
no uniformly dominant fixed choice. Controls added after seeing initial
results, not a preregistered blind trial. The 55-point graph is a new
fixed-seed control. No known optimum supplied to action scoring.

## Next step (V162)

Move the decision to run another exploratory quantum, probe an unknown
cover, exploit a named proof, or continue a retained frontier into the
same costed offer population; make pilot length itself a chosen action
rather than a fixed supplied setting. Score actual measured marginal
information gain and binding/replay cost, distinguish uncertainty from
negative observed evidence, and retain competing tasks when affordable.
Learn/calibrate costs from separate problems, test on held-out families
with fixed matched work and wall-time ceilings, and account for currently
unmetered control work. Keep new search strategies compositional; no
cap-set-specific rule. V161 still has a host-orchestrated recursive policy,
supplied candidate grammar, crude band calibration, fixed weight/pilot,
and no durable resume across processes. It is not a fully learned planner
or an exact dimension-5 solver.

Validation: all 465 regression tests passed on final V161 worktree (nine
new). Inherited file-close warnings remain. Release verification streams
all archive members against manifest, extracts changed/new files and
hardlinks byte-verified unchanged history to a hybrid verification tree
to stay within disk capacity. Not a fully independent extraction.
