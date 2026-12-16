# V182 prospective protocol: acquisition economics
Question: does a protected direct prefix and evidence-gated allocation
reduce wasted acquisition; does checked cheap reversible class admission
reduce redundant work without harming finite coverage? No G2, independent
blind, generalization, optimality or novelty claim.

Nine arms: unchanged V180 direct/raw/witness and V181 direct/fixed/adaptive;
V182 protected, gated, classes. All V182 use unchanged V181 cursor,
planner acquisition order, exact global prescreen, loss and verifier.
Cold literal auto_cut contracts, cost<=5, 30000 task-paid units, 6s inner
wall, 12s watchdog, four case-major concurrent workers. 24 fresh designed
literal tasks (20 arbitrary-finite-map possible, four impossible), authored
only after engine/harness/protocol source freeze. Freeze input manifest
before primary. No tuning after pilots/fresh results; failures preserved.

Protected: initial fixed 1024 candidate trials (or half available paid
budget if smaller) direct, unless earlier certificate/exhaustion. Initial
prescreen/identity cost paid. Target floor half remaining task cap for
direct candidate trials unless direct exhausted/earlier certificate/time.
For any paid non-direct action reserve max(0,target-direct_trials), or zero
if direct exhausted; never allocate more than cap-paid-reserve. Direct
priority also when non-direct work since initial >= direct trials. Atomic
planner work limited by reserve as well as V181 planner cap one third;
partial scan never certified. Planning at same adaptive cadence (4 ticks
or >=2 after non-improvement), same route ranking, raw and constructed
admission caps. Protected vs V181 adaptive conflates reserve/prefix and
its scheduling effects deliberately; no claim isolated individual effect.

Gated: same protected arm, permit planner only when two direct slices
in a row did not improve exact observed loss, or direct exhausted.
Other admitted routes get first two paid slices; subsequent ordinary
eligibility if observed loss is less than direct or equal with positive
last progress, direct exhausted, or at least 16 ticks since last visit.
Direct remains eligible; age ranking unchanged; no proof of dominance,
no permanent removal from the search by loss. Observed finite loss is
guidance, not lower bound nor expected-utility estimator. Gate is a
supplied deterministic policy, not learned.

Classes: same gated arm plus prospective admission deferral only when
new route and earlier representative have same fiber count, matching
type multiset, and row-checked bidirectional coordinate bijection from
identity, permutation, integer negation, +/-1, Boolean complement.
Both maps explicit typed primitive AST (<=1 op per coordinate);
check every source row in both directions. Greedy matching may miss
proofs; no class based solely on equal partition; if check fails or budget
insufficient retain normal admission. Direct never deferred, representative
need not already be admitted. Do not claim cost-bounded grammar equivalence
(cost may expand, search order may differ even at zero-cost permutation);
deferral an empirical admission heuristic, not sound impossibility.
No reactivation of class-deferred routes this version; record them
separately, cap all class work at 1500 paid class_row units. Each check
pays two source column evaluations per dimension per row and two full
row evaluations per tested coordinate pair transformation; checked work
inside plan slice, all charge preflight. CPU and primitive/score-row
checks separately reported; not exact equal compute. Class map tests
do not require exhaustive equivalence proof, only two exact finite maps.

Frozen benchmark runner all nine arms per each case, 216 runs. Report
cuts and obstructions, paid caps, paired case gains/losses, common-success
paid, row compression/feature cost, planner paid, class cost/checks/
deferrals; replay all certificates/partition and witnesses, observed
slice-best loss, budgets/direct prefix/reserve and gate eligibility,
each successful translation both directions on original rows. Replay
does not certify policy optimality or full grammar enumeration.
Record outside-grid implication checks as post-primary diagnostic, not
fed to primary. No inherited 80-case or whole-repo regression claim.

Exposed V181 pilot 05,07,11,16,17: 15 in-process runs separate from primary.
All replayed; all 3 V182 arms solve same two pilot cases (05/11).
05 4479 paid compared to V181 adaptive 3967; 11 protected 5081, gated/
classes 4765 compared to V181 adaptive 6049. 16 classes checked 2
deferrals and spent 1500 class_row, unresolved. Pilot results retained
without policy retuning. Unit tests include bidirectional map and negative
comparison, direct prefix/target, exact obstructions, inherited tests.
