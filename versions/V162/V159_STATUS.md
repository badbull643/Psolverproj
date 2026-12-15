# V159 · Adaptive bound acquisition and exact named reuse

15 December 2026. Opt-in continuation of V158 (see V158_STATUS.md).
All inherited engine source and tests remain unchanged. New module
psolve/adaptive_bounds.py, experiment, unit tests and development records.

## Motivation

V158 proved bounds with externally supplied candidate covers and a supplied
named 27-point proof. V159 selects candidate local proof obligations by
their estimated effect on a global weighted cover and available resources.
A single live task population holds actual term queries, local workers,
proof certificates and coverage/sum proof tasks.

The ranking estimate is a cheap feasible local set size, used ONLY for
selection, never as a certified upper. Repeated local patterns are matched by
size and canonical positional conflict masks, not predicate labels or a
cap-set formula. Candidate work is priced by table entries or local node
allowance. Complete improving covers prioritized; then table constructions;
then retained search quanta. Ordinary T minimum selects the actual offer
and the literal control checks it. A new local_bound task adapter uses the
existing V158 exact table or retained covered search, not a new elementary
mathematical operation. Successful proof is independently replayed before
promotion. Coverage and bound arithmetic are actual ordinary term tasks.
Only complete replay-checked covers enter the global optimizer.

## Primary results (seed 0)

Cold d4: exact checked V156 projected source, not a preloaded V158 proof.
Ten candidates, 66 induced blocks. 512 direct table entries establish 36.
Nested search setup costs 16,914 more table entries (17,426 total).
Pause at 32,768 local nodes, only table root bound 36. Resume exactly the
same worker task to 75,847 nodes; local optimum 9 exact. Independently
replay 75,847 nodes and again 75,847 in cover promotion. Root bound 27.
At 3,000 and 12,000 outer nodes original witness size 18, upper 27.
V158 baseline at 12,000 = [18,48], V158 fixed table = [18,35],
V158 supplied hierarchy = [18,27]. V158 fixed d4 table alone generated
37,896 entries plus 16,912 for its earlier local proof. V159 generates
fewer entries here, but this is not an end-to-end speedup claim;
acquisition, repeated replay, and selection have different costs.

Warm d5: 243 ground points. Four candidate covers, 393,660 restricted
ordered assignments in discovery; 196,830 more in promotion rechecks.
Zero new table entries and zero new local search nodes; named proof
replayed 75,847 nodes during promotion. Exact checked root 81, table
root 108, checked original literal greedy witness 37. No global
projection or global branch search, no exact optimum claim. The original
128 ground/600,000 experiment assignment cap is not changed.

## Unrelated controls

| Problem | Exact | Old branch nodes | Fixed-cover branch nodes | Adaptive branch nodes | Fixed new table entries | Adaptive new table entries |
|---|---:|---:|---:|---:|---:|---:|
| 15-cycle | 7 | 1 | 0 | 0 | 8212 | 4 |
| 4-dimensional binary-cube independence | 8 | 0 | 0 | 0 | 276 | 0 (warm edge proof) |
| Five coupled seven-cycles (35 points) | 15 | 31 | 0 | 0 | 20676 | 132 |

All original witnesses checked. Small exact controls independently
enumerated after acquisition. Coupled graph uses within-component
seven-cycle maximum by exhaustive enumeration and feasible witness of
size 15; cross-component conflicts prevent blind disjointness assumption.
All comparisons use same outer node cap 3000, same original optimizer.
The latter control was added after seeing first two controls trivial.
This establishes limited generality outside cap sets, not statistical
superiority or general dominance under a single resource budget.

## Remaining gaps

- Supplied grammar (coordinate fibers/index chunks and conflict overlap)
  remains, with homogeneous cover schemas. No arbitrary learned
  decomposition grammar or learned strategy. Greedy feasible estimates
  can under/over-prioritize covers and miss improvements.
- One new small control adapter local_bound and host orchestration; not
  a fully self-derived recursive symbolic acquisition policy.
- Nested cover construction uses prior fixed V158 grammar; table entries
  are metered, but not every verifier, ranking and interpreter operation.
- Replays are correctly charged separately, but repeated exact proof replay
  can dominate practical cost. Warm reuse is not zero CPU.
- Worker proof limit remains 100,000 nodes; failed proofs are not promoted.
  Retains in-memory state across quanta, not persisted live frontier across
  process restart. Mixed-size covers are skipped.
- Still no strengthening beyond 81 for d5, no global d5 optimizer.

Next: make acquisition recursive through the SAME task population, using
explicit cost/evidence dependencies and resumable partial-proof tasks;
reuse checked proof replay within an exact context and use remaining budget
to search for different overlapping or non-coordinate covers. Test cold and
warm on less structurally convenient instances with unified measured cost.

Validation: 448 unit/regression tests passed in the V159 worktree (seven
new tests). Inherited tests emit pre-existing file-close warnings.
Release verification streams each ZIP member against the manifest,
extracts changed/new members, and hardlinks byte-verified unchanged
history into a hybrid verification tree to avoid exceeding disk capacity.
This is not a complete independently extracted archive regression run.
