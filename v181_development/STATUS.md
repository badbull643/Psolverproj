# V181: joint search of information and realizability

**Disposition: resumable joint search implemented and verified; adaptive policy not promoted.** 15/20 strict finite cuts for V181 direct, fixed and adaptive, and V180 direct/raw; V180 witness 14/20. All six arms solve the four impossible controls exactly. Same 15 positive IDs solved by all except witness (misses 11); all arms unresolved on 07, 08, 12, 16, 17. No increased coverage from adaptive selection. Adaptive pays more than fixed or direct on common successes.

Parent V180 final `153fba4c94f1a970249e0c4a4dccd6b4ac57ba00`.
Engine/protocol source freeze `95e7e5829b9dc648be7251de927e1a704b1b7f12`;
input freeze `3134b2ebbe12b4d40e6cc6821fb6d3f1a17f65a2`.
135 source freeze blobs and 163 input freeze blobs matched local Git
identities remotely; SHA256 manifests checked before and after evaluation.
24 fresh deliberately authored literal tasks after engine freeze, not blind,
independently curated or representative. 144 cold runs, all independently
replayed, zero process failures or watchdogs, 49 unit tests passed both
before and after evaluation. No retuning after pilot or midrun changes.
The early unit test failure is preserved; the independent loss check
originally counted strictness outside middle rows and was corrected before
freeze. Pilot data and logs retained separately.

## Mechanism

For the finite product grid U, let A, B, C be truth sets from the
literal task. In addition to B subset C, seek
A proper subset L proper subset C. Exact prescreen and fiber-feasibility
theorem from V180, unchanged. For every Boolean candidate evaluate

    loss = |A minus L| + |(L union B) minus C|
           + 1[L intersects (C minus A) is empty]
           + 1[(C minus A) minus L is empty].

The first terms count violated original row implications (overlap is
impossible once A subset C is established); the last two count strictness
failures. Quotient-fiber weights reproduce this integer exactly, independently
checked against original rows for every observed slice-best expression.
Zero loss plus replay establishes a valid finite cut. Positive loss
is only a property of a concrete program, **not** a lower bound on a
representation's attainable loss. The age/progress policy is supplied,
not learned, not guaranteed better than direct.

Cursor registers, semantic deduplication, root probes and best candidate
persist in memory across paid slices. Unit test verifies pause/resume
equivalence under identical search. No disk restart/checkpoint facility.
Interleave direct/raw and constructed routes. Planner visits acquire
feasible offers by exact collision/strictness filtering; typed finite
primitive enumeration builds actual separators on admitted interfaces.
All six modes have identical task cap 30,000 paid units, 6s wall, cost 5;
CPU and extra score/primitive check counts are reported separately. See
V181_PROTOCOL.md and HARDCODED.md for exact policies and limitations.

## Primary outcomes

| Arm | Cuts /20 | Obstructions /4 | Compressed successes | Constructed-feature successes | All paid | Paid on its solved positives | CPU seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| V180 direct | 15 | 4 | 0 | 0 | 170310 | 20287 | 9.805 |
| V180 raw | 15 | 4 | 12 | 0 | 172770 | 22747 | 9.868 |
| V180 witness | 14 | 4 | 14 | 13 | 229906 | 49883 | 9.257 |
| V181 direct | 15 | 4 | 0 | 0 | 169016 | 18993 | 10.089 |
| V181 fixed | 15 | 4 | 2 | 1 | 174348 | 24325 | 8.972 |
| V181 adaptive | 15 | 4 | 4 | 1 | 178522 | 28499 | 8.160 |

On the identical 15 common successes, adaptive paid +17.16% vs fixed
(28499 vs 24325; cheaper 1, equal 8, dearer 6) and +50.05% vs direct
(28499 vs 18993; cheaper 1, equal 7, dearer 7). Adaptive vs V180 witness
on the identical 14 common successes: 22450 vs 49883 (-54.99%),
cheaper 12 and dearer 2, and adaptive additionally solves 11. But witness
compresses most, and raw is more economical than adaptive on all 15
common successful inputs (22747 vs 28499). Adaptive total paid +2.39%
vs fixed; total score row checks 612609 vs 692012, primitive row evaluations
6207695 vs 6867026. The single concurrent CPU measurements are descriptive,
not a claim of timing superiority or exact equal compute. V181-direct vs
V180-direct includes interface accounting and kernel changes, so the
small paid reduction does not isolate a kernel effect.

V181 fixed: 45 feasible offers incl 20 identities, 41 started, 661 events,
35531 planner-paid units, 439 checked witness skips.
V181 adaptive: 46 offers incl 20 identities, 42 started, 674 events,
43373 planner-paid units, 530 checked witness skips. Independent original
row check covers each recorded best candidate, every checked skip,
partition, paid event and transport certificate. It does not independently
exhaustively prove the grammar enumeration complete, nor independently
derive optimal scheduling choices. All paid caps respected.

## Mechanism-level positive and negative findings

Case 05 squared signed difference: direct uses 25 input rows and 7136
paid units; fixed discovers difference feature on 13 fibers at 6527;
adaptive spends 1796 planner, 1792 direct trials, 302 feature-route
trials plus 77 initial units = 3967 paid (44.4% below direct).
The acquired feature is x-y, not supplied. Expanded separator and all
finite implications checked. V180 witness already solves it cheaper (2779).
This proves adaptive switching can use useful discovered representations,
not a novel theorem or aggregate improvement.

Case 11 coupled comparative chain: neither portfolio acquires any
alternative feasible offer. Adaptive planner spends 2862, delaying the
same successful direct route (6049 vs 3187), fixed 4441. Case 16 two
pair inputs: adaptive admits 9 of 13 feasible offers, each has 30 fibers
(no compression); many alternate expressions are near-equivalent
coordinate encodings, direct best loss 3 vs the other probed routes 5,
all fail at cap. Case 12 planner exhausts its 10000 paid cap without
successful acquisition; direct's best loss 6, alternate 8. Case 07
25-fiber raw route reaches loss 2, vs direct 4; neither reaches zero.
Case 08 all four started routes stop at loss 11. Case 17 alternate
route reaches loss 7 compared with direct 6. These are observations
rather than proof of impossibility or inability of bounded grammar.

## Exposed pilot (excluded from results)

15 warm/in-process development runs on V180 inputs 05,13,14,15,17.
Case 13 three-way sum: direct unresolved at 30000, fixed 26749,
adaptive 15652; both produce a 22-fiber cut. 15 all solve (1437,
2031,2610 respectively); 17 direct 6592 and fixed 27105, adaptive
unresolved. 05 and 14 all unresolved. Pilot policy was not tuned to
hide the negative; all 15 pilot records independently replayed.
These are exposed development cases, not held-out evidence.

## Post-primary diagnostic

Independent expanded-grid implication checks, with integer values
[-5,-2,0,1,5], all combinations per pair and both Boolean values; not a
superset of every original grid, not a universal proof. V181 direct,
fixed and adaptive each 3/15 cuts with violations (36 offending rows
out of 1142 checked per arm). V180 direct 3/15; raw 4/15; witness 4/14.
No counterexamples fed back or optimization applied. Do not interpret
passed finite extensions as symbolic generalization.

## Decision

Keep V181 as a research checkpoint and direct/raw baseline; do not
promote the adaptive policy. Key bottleneck is **value of acquisition**:
feasibility, compression and partial loss are informative but not
sufficient proxies for cheap realizability. V182 should attack
representation acquisition waste and progress calibration, with protected
direct effort, explicit opportunity-cost controls, and only afterward
counterexample refinement. See RESEARCH_HANDOFF.md.

No independent blind evaluation, full inherited 80-case regression, G2,
whole-repository verification, symbolic theorem, novelty or general
mathematics-solving claim. All named operators, costs, caps and
heuristics supplied by assistant; project inspiration and research
direction from Daniel. Negative and failed records are not discarded.
