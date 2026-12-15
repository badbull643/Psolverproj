# Psolver V161 — End-to-end challenge
15 December 2026. Benchmark only; engine source is unchanged.

## Protocol and isolation
Three primary symbolic problems and budgets were fixed before execution
and recorded in runs/end_to_end_challenge/protocol.json. Each problem starts
with a fresh V157 proof-first runtime with empty target certificate catalog,
then a fresh V161 local-proof catalog, in the same actual task population.
The inherited generally learned procedure library and policy remain available;
no previous target certificate, conflict family, numeric optimum, solution,
or decomposition is supplied. The harness chooses problem parameters and
calls the existing admission/representation discovery, cost-aware
optimization and verifier interfaces; it does not manually construct a
representation program, local cover, mathematical bound, or witness.

PF selects an admissible smaller variant, constructs a typed program and
checks exact quantifier transport of the original target. The driver
extracts the forbidden supports ONLY from that checked program certificate,
binds them to the exact original ground and invokes V161. If synthesis is
bounded-unrepresented, the predeclared existing generic complete projection
fallback is available; it was not needed in the three initial cases.
A fresh verifier checks the root proof DAG, replays exact transport,
independently enumerates original bad ordered assignments and compares
minimal forbidden supports, and checks the literal original witness.
Direct optimizer comparisons run only after the result is saved and do
not inform the policy. Original term and exact certificates included.

Bounds and resource caps: representation trial cap 6144 (transfer 16),
representation wall 75 seconds checked at stage boundary, max variant
radius/cap 64; original assignment cap 600000; V161 112000 total branch
nodes, 100000 per root worker, weighted work cap 8M, node weight 32,
initial direct pilot 128. Work proxy counts table entries, branch nodes
and replay/source checks as in V161; not all CPU/control overhead and
representation work is charged to that proxy. Representation, optimization,
independent proof verification and baseline times recorded separately.
Comparison node cap 100000, 35-second wall cutoff per stage.
The grid7 stress and extended incumbent search are separate follow-ups
chosen after the primary protocol, not predeclared blind tests.

## Primary results
| Problem | Nominal subsets | Auto representation trials | Initial result | Direct after 100K max nodes | Final verified result |
|---|---:|---:|---|---|---|
| No three collinear, 6x6 | 68,719,476,736 | 1536 | [11,12] | [11,15] | [12,12] after extended incumbent |
| No 3-term arithmetic progression, 0..28 | 536,870,912 | 1536 | [11,11] | [11,11] (17248 nodes) | [11,11] |
| Cap set F3^3 | 134,217,728 | 1536 | [9,9] | [9,10] | [9,9] |

All three synthesized and transported the same general composition identity
from their own training variants, with cold catalog/no cross-target proof
reuse. Training parameters selected by engine: grid6 N=3, interval N=12,
cap3 N=2. No target optimum in protocol or solver.
No-three-in-line 6x6: exact 372 forbidden triples, 46,656 original ordered
assignments. Correct local row/column partitions discovered by generic grammar:
one exact six-point table, 64 entries, reused across both partitions to
prove upper 12. 100128 construction nodes (128 discarded direct pilot +
100000 covered search), 100000 replay nodes. Initial incumbent 11.
Post-initial generic extended incumbent schedule (64 seed batches, 256
restarts each, stops at previously proved upper) reached 12 in first
256-restart batch, checked original literal condition and entire proof
again. No configuration supplied to search. Solution:
(0,2),(0,4),(1,0),(1,4),(2,0),(2,2),
(3,3),(3,5),(4,1),(4,5),(5,1),(5,3).
Initial end-to-end measured 29.64s; separate extended and replay 7.17s.
Direct at 3000 nodes [11,19]; direct 100000 [11,15].

Important cost diagnosis (posthoc, NOT part of original autonomous run):
the existing cover-only proof form already checks upper 12 from that
64-entry table, with NO root branch search replay. After the new witness
was found, a separately replayed cover-only certificate verifies the
whole exact result. The root 100000-node search did not tighten either
endpoint over the cover and incumbent. This is a failure of resource
allocation, not mathematical representation or inference.

Interval29: exact 196 forbidden triples, 24,389 original assignments.
V161 chose to continue the retained direct search, no table entries or
subordinate proof construction; 17248 construction and replay nodes.
Solution {2,4,5,9,10,12,17,21,23,26,27}. Initial end-to-end 53.19s,
representation training 51.11s, optimization 1.08s including replay.
Direct 3000 [11,13] and exact 11 at same 17248; no optimization speedup;
representation discovery dominates the cost for this instance.

Cap3: exact 117 forbidden triples, 19,683 original assignments.
One 512-entry exact table reused across three covers, 75910 covered
proof nodes + 128 direct pilot = 76038 construction, 75910 replay.
Direct 3000 [9,13], 100000 [9,10]. Initial end-to-end 13.91s.
Cover-only upper 12, actual search tightened 9, unlike grid6.
Every witness and full representation-to-optimization proof was independently
checked. Times from this run, no claim of general scalability or exact
optimality for unresolved cases.

## Implications
This directly tests the engine's proposed ability to represent a problem,
reduce it, acquire reusable evidence, decide whether to pursue evidence or
direct search, and certify a mathematical result. It works on distinct
literal conditions and not only the historical cap-set input.
The strongest remaining obstacle is control of marginal INFORMATION:
acquiring a tighter certified upper and discovering a larger feasible
incumbent are DIFFERENT objectives. On grid6 the correct upper existed
early; spending the whole root allowance on that search was wasteful;
generic incumbent exploration closed the gap. On cap3 the upper needed
real branch search; incumbent search was already done. Next direction:
make incumbent improvement, upper-bound refinement, representation
acquisition/reuse, and continued search live alternatives using original
constraints and measured costs. Do not add a specialized collinearity or
progression primitive. Explore adaptive timing without relying on fixed
pilot size. The benchmark uses a host driver for the end-to-end phases;
there is not yet a fully autonomous cross-phase scheduler. Generic
inherited grammar and learned library are still supplied.

## Separate scaling stress: 7x7 no-three-in-line

Additional cold target with same expression and budgets; same 3x3 training
variant selected. 49 vertices, 562,949,953,421,312 possible subsets,
117,649 original ordered assignments, 824 exact minimal forbidden triples.
Representation discovery 1536 trials / 8.23s. Initial optimizer 52.35s,
initial end-to-end 89.12s including independent rechecks. Same general
partition grammar obtains a single 128-entry table for seven-point local
lines with optimum 2; row and column covers yield upper 14. 100128
constructed branch nodes, 100000 replay nodes, initial [13,14].
Direct optimizer after 3000 nodes [13,27], after 100000 [13,24].
Generic extended incumbent search reached 14 on the second 256-restart
batch, 512 total; full chain independently verified exact [14,14].
Extended run and recheck 27.94s. No target solution or expected optimum
supplied. Actual arrangement:
(0,3),(0,5),(1,3),(1,4),(2,0),(2,6),(3,1),(3,4),
(4,5),(4,6),(5,1),(5,2),(6,0),(6,2).
Posthoc cover-only proof independently checks 14 with 128 table entries
and zero root branch replay, confirming the same wasted root allocation
as 6x6. A separate exploratory incumbent stage was orchestrated after the
initial partial answer, fixed generic budget, not chosen by V161 itself.

## Final validation and decision
All four target results eventually exact, two under initial fixed budget
(interval29, cap3) and two after the separately bounded generic incumbent
extension. No new engine rules or source changes. The test harness is
not a claim of one fully self-scheduling cross-phase engine; host glue
invokes previous existing components and verifies the binding of outputs.
Inherited regression suite independently run in this challenge worktree:
465 tests passed, inherited file-close warnings unchanged. Whole release
archive member hashes checked; changed/new members extracted with
unchanged byte-verified history hardlinked into hybrid verification tree
to stay within available disk. No claim of full independent extraction.
