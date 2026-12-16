# V183 — dynamic route admission and focused realization

**Disposition: bounded rotation demonstrably broadens route exploration;
debt improves paid cost modestly over V182 gated; no fresh coverage gain
over V181 adaptive or V182 gated. Do not promote by aggregate success
count alone.** All three V183 methods solve the same 14/20 positives as
V182 gated and V181 adaptive; V181 direct and V180 raw 12/20, V180 witness
11/20 (different subset). All eight arms certify four global impossibilities,
192 cold processes independently replayed, zero failures/watchdogs.
56 unit tests passed before and after; source/input hashes unchanged.

Parent V182 archival commit `2f23646987979744b44195f13ea765aaf25be4ce`.
Source/protocol remote prospective freeze
`7f6a272ddccd76894d43a14949c92a6927c762bc` (142 checked blob identities),
fresh literal inputs authored after source freeze, input commit
`df558c0f886cac25ae73414c3b2558361b032f52` (172 checked identities),
prior to primary. Designed fresh 24 tasks (20 finite arbitrary-feasible,
4 global impossible); not independent blind/representative.
Local freeze manifests in archive. No policy retuning after pilot,
no source change after freeze, no full inherited 80-case regression.

## Method

Keep V181 resumable cursor and exact original-row/fiber/transport checks,
V182 protected direct effort, gated exploration and paid planner bound.
Constructed offers initially use up to eight active cursor slots.
When full, oldest unadmitted offer can displace a route with two completed
slices in current activation, worst observed-loss/progress rank. Paused
cursor retains state; sixteen total active/paused cursor objects per task
(not hard byte memory cap; all offer metadata/quotient data retained).
When retained cap full, worst paused is retired, releases state but keeps
paid accounting and best expression; never restarted. Completed
constructed cursor releases state. Resume paused when free slots or
worse active/age-eight rule, no new evaluation until selected. Raw and
direct never evicted. FIFO new admission and rotation combined vs V182
gated, so not isolated individual effects. Loss not proof of dominance.
Debt prioritizes oldest eligible alternative with <2 total paid slices;
focus can prioritize alternate with strictly better observed loss than
direct, limited to four focus-selected nondirect visits before an
ordinary/debt nondirect visit resets quota. Gated direct reserve and
planner decisions retain priority. No guarantee every acquired route
gets two slices or any slice before cap. No class checks in V183.

## Primary outcomes

| Arm | Cuts /20 | Obstructions /4 | Compressed | Constructed | All paid | Paid solved positives |
|---|---:|---:|---:|---:|---:|---:|
| V180 raw | 12 | 4 | 8 | 0 | 257582 | 17565 |
| V180 witness | 11 | 4 | 11 | 10 | 335248 | 65231 |
| V181 direct | 12 | 4 | 0 | 0 | 254034 | 14017 |
| V181 adaptive | 14 | 4 | 5 | 4 | 228800 | 48783 |
| V182 gated | 14 | 4 | 2 | 2 | 230753 | 50736 |
| V183 rotate | 14 | 4 | 2 | 2 | 232289 | 52272 |
| V183 debt | 14 | 4 | 2 | 2 | 229025 | 49008 |
| V183 focus | 14 | 4 | 2 | 2 | 229025 | 49008 |

Same 14 successful IDs for V181 adaptive, V182 gated and all V183
(01,02,03,04,05,07,08,09,10,13,14,18,19,20).
V181 direct and V180 raw miss 04/09 in addition to six unresolved for
all arms (06,11,12,15,16,17). V180 witness solves both 04/09 but misses
05/07/08 that adaptive portfolios solve. Oracle union 14/20, actually
achieved by adaptive/gated/new methods. No greater union claim.

Paired same-case results:
- Rotate vs gated: 52272 vs 50736 (+3.03%; 1 dearer, 13 equal); no coverage gain.
- Debt vs rotate: 49008 vs 52272 (-6.24%; 2 cheaper, 1 dearer, 11 equal).
- Debt vs gated: 49008 vs 50736 (-3.41%; 2 cheaper, 1 dearer, 11 equal).
- Focus vs debt: same paid on each case, 16 focus decisions and differing
  route work/score counts but aggregate paid/coverage identical.
- Debt vs V181 adaptive: 49008 vs 48783 (+0.46%; 7 cheaper, 2 dearer,
  5 equal), so no overall economy beyond adaptive.
- Debt vs V181 direct on 12 common successes: 21290 vs 14017 (+51.89%;
  6 dearer, 6 equal), plus two fresh solutions 04/09 not found by direct.
- Debt vs V180 witness on 11 common successes: 39201 vs 65231 (-39.90%;
  9 cheaper, 2 dearer), plus 05/07/08.
- All-paid debt vs gated -0.75%, vs V181 adaptive +0.10%.
These are designed finite cases and paid proxies, not a statistical
generalization or equal CPU budget. CPU and row-work counts retained;
one concurrent execution not robust timing evidence.

## Admission funnel and checked transitions

| Arm | Offers | Admitted | Actually probed | Constructed actually probed | Never admitted | Admitted zero trials | Pause | Resume | Retire |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| V182 gated | 146 | 69 | 69 | 47 | 77 | 0 | 0 | 0 | 0 |
| V183 rotate | 146 | 117 | 116 | 94 | 29 | 1 | 52 | 4 | 17 |
| V183 debt | 146 | 124 | 97 | 75 | 22 | 27 | 65 | 10 | 24 |
| V183 focus | 146 | 124 | 97 | 75 | 22 | 27 | 65 | 10 | 24 |

Each V183 obeys peak eight active, sixteen retained constructed cursors.
Independent replay checks transition states, FIFO new constructed admission,
two slices per displaced active activation, retirement and snapshots,
paused states not searched, per-route paid totals, direct reserve and
eligibility, debt/focus eligible sets and quota, each recorded best-loss
program, exact partition and finite cut certificates. Does not certify
policy optimality, all route ranks independently, exhaustive grammar
completeness or hard memory footprint. On all 18 new-arm cap-limited
records direct reserve check passes while direct live.
Admission is not a paid probe: 27 zero-paid admitted in debt/focus.
Rotation doubles actual constructed probed count but not coverage.
A wider search may dilute realization; scheduling policy not learned.

## Mechanism results

Fresh 04 squared sum: V181 direct unresolved; debt/focus discover x+y,
15 fibers, cut at 4475 vs V182 gated 4731 and V181 adaptive 3963.
V180 witness even cheaper 2453. Fresh 09 repeated-variable signed sum:
V182 and V183 find [pair(x,y), y<z], 35 fibers; debt/focus 23243 vs
rotate 26827 and gated 25291. V180 witness 11010 and adaptive 15996.
Debt skips some low-value route work, not a new coverage gain.
Fresh 16 pair product: gated 9/29 offers probed, rotate 25/29,
debt/focus 22/29; all best loss 3 and unresolved. 17 rotate 25/25,
gated 9/25, all best loss 2 and unresolved. A checked but nonzero loss
is not an impossibility theorem.

Exposed pilot prior V182 cases (excluded): 05 focus recovers finite cut
at 27091 where gated/rotate/debt unresolved; all 3 new 09 at 20331,
11 at 4999; 10/16 all unresolved. In 10 the exact V180 witness feature
route 18 obtains 161 rotate trials, vs zero in V182 gated; debt/focus
admit but never probe it (finite paid cap). Pilot 16 rotate probes 25/25,
debt/focus 24/25, no solutions. 15 pilot records independently replayed,
no tuning on them.

Separate post-primary exposed route-only diagnostic: retrospectively
supply V180 witness's winning features from V182 case 05 (x+y) or 10
[(x+y), pair(x,z)] to unchanged V181 cursor with 30000 separator-only
budget and no acquisition charge. It finds exact checked separator
at 4701 and 5114 respectively. This establishes those specific
representations are realizable by this cursor with sufficient trials,
not that a shared-budget policy would choose them or solve at that cost
including acquisition. V180 original witness total 4727/17427; kernels,
budgets and accounting differ. This pinpoints realization investment
as well as admission: 161 paid trials insufficient on exposed 10; no
claim minimal trial count across all search algorithms. No supplied
witness feature used in primary search or fresh tests.

Post-primary expanded-grid implication stress test integer
[-5,-2,0,1,5], all pair combos and Booleans. Each V183 arm 2/14 cuts with
violations (12 offending rows/1467 checked), V182/V181 adaptive same.
V181 direct/V180 raw 1/12 (10/1317), V180 witness 2/11 (12/592),
different solved subset. No feedback into engine or claim of unbounded
symbolic truth; not a superset of all original grids.

## Decision
Keep dynamic policies as research ablations; no default promotion.
The concrete bottleneck has advanced from discovering features to
admission to investing enough separator trials in the right representation.
V184: test staged realization investment vs wider probes, including
calibrating same-interface separator trial curves and a protected
witness-priority exploitation arm. Compare opportunity cost, avoid
training on exposed cases. Consider separately counterexample-guided
refinement and independent blind tests. See handoff.

Assistant supplied all policies/caps/test cases, project direction from
Daniel. No independent blind evaluation, full inherited 80-case regression,
G2, whole-repository check, external novelty, symbolic proof or general
mathematics-solving claim.
