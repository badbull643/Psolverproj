# V182 — protected effort, acquisition gates, reversible classes

**Disposition: modest improvement over V181 adaptive; direct/raw remain
stronger economic baselines; do not promote V182 as default.** All three
V182 modes certify 13/20 positive and all four impossible; V181 adaptive
12/20, V181 direct/fixed and V180 direct/raw 13/20, V180 witness 12/20 with
two unique successes. V182 gated recovers case 09 lost by V181 adaptive,
reduces paid work on their 12 common solved positives, but spends much more
than uninterrupted direct on its 13 successes. V182 class deferral did not
improve coverage or paid success cost over gated.

Parent V181 `cdf5bf38f3fa1b737606e47531281486876449ec`.
Local source freeze before task authorship:
2026-12-15T18:39:05Z, engine manifest SHA256
4d0af476af9f606243f42a3f57f679e2f61d0410cdcbaf029a87209d34d76144.
Local input freeze before execution:
2026-12-15T18:39:27Z, input manifest SHA256
9adf306873dff608b436b63c1851b563160c63d3a4391cf6ad31cda11c12c77e.
Initial remote source freeze upload was blocked pending version-specific
publication permission. Local hashes checked before/after; any later
publication is archival, not an independently remote-timestamped
prospective freeze. Separate 24 literal designed fresh cases after local
source freeze; not independently blind or representative.
216 cold child processes, all replayed, zero process failures/watchdogs.
53 unit tests pass before/after. No source or policy change after source
freeze; pilot preserved and excluded. No whole inherited 80-case run.

## Method and mathematical scope

Same V181 cursor, candidate loss, acquisition order, exact finite prescreen,
fiber feasibility and transport certificate. Let A,B,C be source truth sets,
L the separator; seek A proper subset L proper subset C and B subset C.
V182 protects 1024 direct candidate evaluations initially unless earlier
success/exhaustion, reserves half the remaining paid cap for direct effort
unless earlier success/exhaustion/wall. Proof of budget reservation:
if initial cost is s and target floor((cap-s)/2), every non-direct paid
action is bounded by cap-current-max(0,target-direct_paid). At paid cap,
if direct is live, direct_paid >= target. This is an allocation invariant,
not a guarantee of solvability within the reserved share. All 21 new-arm
cap-limited records satisfy it.

Gated additionally waits for two non-improving direct slices before
planning, and compares exact observed alternative loss to direct after
two trial slices. Low-loss alternative and delayed rechecks can compete.
Observed loss is not a bound on attainable loss; no learning or proof
of economic optimality. Classes add a checked bidirectional finite map
between same-dimension, matching-type, same-fiber-count routes using
identity/permutation, additive +/-1, negation, Boolean complement.
All maps explicit expressions checked on original rows; equal partition
alone never sufficient. Even checked maps cannot guarantee same
cost-bounded grammar realizability: expanding representations may inflate
cost, and permutation may change search order. Deferring alternatives is
an empirical heuristic; no permanent mathematical exclusion. Direct
always retained. Class tests themselves charged (up to 1500/case).

## Primary results

| Mode | Cuts /20 | Obstructions /4 | Compressed | Constructed feature | All paid | Paid solved positives |
|---|---:|---:|---:|---:|---:|---:|
| V180 direct | 13 | 4 | 0 | 0 | 236990 | 26977 |
| V180 raw | 13 | 4 | 9 | 0 | 239372 | 29359 |
| V180 witness | 12 | 4 | 11 | 10 | 307362 | 67349 |
| V181 direct | 13 | 4 | 0 | 0 | 235956 | 25943 |
| V181 fixed | 13 | 4 | 0 | 0 | 258812 | 48799 |
| V181 adaptive | 12 | 4 | 2 | 0 | 271192 | 31179 |
| V182 protected | 13 | 4 | 0 | 0 | 256776 | 46763 |
| V182 gated | 13 | 4 | 0 | 0 | 254864 | 44851 |
| V182 classes | 13 | 4 | 0 | 0 | 255977 | 45964 |

Paired common-success results:
- Protected vs adaptive: +case 09, no losses, 26450 vs 31179 on 12
  common successes (-15.17%; 5 cheaper, 7 equal). All-paid -5.32%.
- Gated vs protected: same 13 cases 44851 vs 46763 (-4.09%; 3 cheaper,
  9 equal, 1 dearer). Planner paid 53245 vs 54133.
- Gated vs adaptive: 24520 vs 31179 (-21.36%; 5 cheaper, 7 equal),
  plus recovery of 09. Total paid -6.02%.
- Gated vs direct: same 13 cases 44851 vs 25943 (+72.88%; 0 cheaper,
  8 equal, 5 dearer). Total paid +8.01%. All V182 successes use direct.
- Classes vs gated: same 13 cases 45964 vs 44851 (+2.48%; 0 cheaper,
  11 equal, 2 dearer). 162 class tests, 5 checked deferrals, 6830 class-row
  charges; 58688 planner-paid vs 53245; 105 vs 114 offers, 68 started each.
  Class costs counted inside planner paid. Class deferrals not necessarily
  fewer active cursors because another admitted alternative replaces one.
- Gated vs V180 raw: 44851 vs 29359 on same 13 cases (+52.77%), raw
  compresses 9 vs gated zero.

These are designed finite cases and paid proxies, not a statistical
generalization or exact equal CPU budget. CPU/primitive row/score rows
retained; concurrent times descriptive. All three new arms have seven
paid-cap unresolved positives. Across all nine methods five are
unresolved (08,12,15,16,17). Oracle union of *observed* successes is
15/20: direct solves 13, witness independently solves 05/10 that direct
misses, while witness misses 06/09/11. Union is not an actual policy
at shared budget; do not claim 15/20 solver achieved.

## Mechanism findings

09 (shifted three-input total): V181 direct solves at 10313, adaptive
fails at cap, V182 protected 20313, gated 20331, classes 20444. Protected
effort recovers direct solution; gated does not improve this case. No
new solution beyond direct.

05 (squared signed sum): V180 witness discovers x+y (14 fibers) and
solves at 4727, separator cost 4, expanded cost 6. V182 gated also acquires
the exact same expression, probes it 1792 trials with best loss 1; classes
1536 trials best loss 1, both unresolved. V181 cursor and V180 root
lookahead have different caps/ordering. Cannot infer V182 would solve
with just another 586 trials merely from V180 trial count. This is a
realizability probe-budget/strategy discrepancy, not absence of information.

10 (product of sum versus independent coordinate): V180 witness solves
17427 with [(x+y), pair(x,z)] (75 fibers, expanded cost 6).
All V182 variants fail. Gated and classes acquired the identical
features as offer 18, but it remained unstarted because earlier routes
filled eight constructed admission slots; earlier routes have best losses
worse than direct (14). This is admission bottleneck rather than failure
to discover the useful representation. Class-aware deferral only removes
a few alternatives; does not guarantee useful offers get a probe.

16 (pair cross-coordinate): 25 offers, class cost 1440, one deferral,
best observed loss 3, no solution. 05 also pays 1150 class units and
defers the negated total; 06 pays 1000 without deferral and raises solve
cost by 1000; 09 pays 1500, two deferrals but does not improve acquisition.
No evidence class policy economically pays off; class certificates sound
on finite rows but insufficient to protect useful route admission.

## Exposed pilot and post-primary diagnostic

V181 cases 05,07,11,16,17 x 3 new arms, 15 in-process records,
independent replay. All 3 arms solve 05/11 only; 05 at 4479 vs earlier
adaptive 3967, 11 at 5081 protected and 4765 gated/classes vs 6049.
16 classes defers two routes at 1500 paid class-row; all unresolved.
Not scored; no retune.

Extended-grid diagnostic integers [-5,-2,0,1,5], all pair combinations/
Boolean values. 2/13 V182 cuts each arm violate implications (22
offending rows among 1057 checked), same as V181 direct. V180 witness
and V181 adaptive each 1/12 (20/932, different success subsets).
No counterexample feedback, not a superset of all original grids,
no symbolic generalization. Passing this grid is not universal proof.

## Decision

Retain protected/gated as useful ablations, not default. Prefer direct
and V180 raw/witness as strong complementary controls. Next tackle
dynamic admission with revocable bounded cursor slots, rank by probe
value and explicit search opportunity cost, and test V180-style
witness-priority full candidate search control. Crucially distinguish
"discovered but unprobed" from "probed but unrealized." See handoff.
No independent blind test, G2, general solver, external novelty,
whole-repository or full historical regression claim. Supplied policies
and cases by assistant, mathematical direction from Daniel.
