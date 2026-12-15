# V134 · Learned internal agenda action and subgoal guidance

15 December 2026. Standalone checkpoint derived from V133. Prior status:
runs/v134_development/V133_STATUS.md. Existing kernel, prior libraries,
whole-problem adaptive policy, and historical descriptors remain intact.

## Implementation

- **Recorded search decisions.** Optional trace records each accepted
  state with original cost priority, parent state and associated action
  event; each actual expansion records selected subgoal and structural
  alternatives, attempted fact/definition matches, mismatches, guard
  rejections, accepted child IDs, deduplications, budget omissions,
  main and guard probes, and checked completion IDs. Direct arithmetic
  probes are charged to the expansion (not assigned a learned individual
  definition token), leaf work remains separately measured. Interruptions
  are not asserted to be incompatibilities. Trace consistency checks
  link all accepted state IDs to exactly one parent event and check
  expanded IDs, event counts, probe totals and completion counts.
  Deterministic search replay checks recorded feature values and
  all resource observations; the proof kernel independently verifies
  the resulting original-context DAG.
- **Observed lineage utility.** Credit only edges on actual ancestry of
  concrete checked completion states, and only runs with a verified
  report proof bundle. This credit is observational, not a proof of
  counterfactual causality or a claim that every credited call appears
  in the optimizer's selected minimal DAG. Unpopped accepted children are
  recorded as censored, excluded from reward denominator; visited but
  uncredited edges are not refutations. Aggregate attempted, accepted,
  visited, credited and censored counts, guard work and distinct
  credited source contexts (available roots included). Reward
  floor(8 * credited / (visited + 1)), capped at 8. For subgoal selections
  use selected expansions instead of visited children. Require credit
  from >=2 distinct training contexts and positive reward. At most 512
  entries per table. No credit from validation or transfer traces.
- **Structural context features.** Coarse feature: goal operator,
  immediate child operators and capped unresolved-meta count. Context
  feature includes coarse feature, available original root tag set,
  capped remaining depth, current same-tag established-fact count, and
  pending-goal count. Action identity is root/derived fact class or
  certified definition ID + output index (no individual fact names,
  concrete numeric constants, variable names, task IDs or truth labels).
  Subgoal profiles store these goal features. Unknown keys get zero
  reward; no action is pruned by empirical score.
- **Shared frontier.** Original cost heap and learned priority heap point
  to the same accepted state IDs. Learned key is 4*original first
  priority minus bounded cumulative reward (max 96), with original
  remaining tie-breaks. Stable descending learned rewards order
  definition candidates and root/derived fact classes on guided pops;
  learned subgoal utility can choose a different pending obligation.
  Every fourth *actual* expansion pops the original cost heap; stale
  entries do not count. On base pops, original goal and action ordering
  applies. All accepted states remain available in both queues until
  popped once. Neutral guide is a counterfactual same-queue control
  with no rewards. This fairness is for accepted shared frontier states,
  NOT a separate complete baseline search: changed goal order and
  finite state/trial budgets can alter which states ever enter the
  frontier. Original rigid dispatch, support checks, sorted unification,
  cycle checks, state deduplication, archive and checker are unchanged.
- **Finite policy optimisation.** `dom_action_policies` evaluates seven
  candidates (baseline, neutral, action-only coarse/context, joint
  coarse/context, strongly weighted context). Learn observation tables
  from two original priority traces per training task, primitive and
  action count. Fit reward tables only on train, choose candidate
  profile by ordinary lexicographic minimum + existential witness on
  separate validation. Rank eligibility/coverage/open negative counts,
  checked proof work/information, conservative objective probes (open
  cases charged original full probe envelope as in V133), completed
  expansion/index costs, number of reward entries. Measure actual
  agenda, guard and leaf probes and guidance lookups separately. No
  claim that probe count is elapsed-time cost.
- **Deployment.** `Grammar.action_guidance` is optional canonical
  profile text, requiring context dispatch and agenda and matching the
  certified agenda grammar fingerprint. Old descriptors omit this field
  and optional trace flag by default. Ordinary synthesis plan actions
  use the guided agenda. `PSOLVE_GUIDED_GRAMMAR` loads the complete
  selected guided grammar, or the composed grammar with V133 adaptive
  whole-problem routing. V133 reduced lean/leaf/direct pilots strip
  the full-grammar guidance (fingerprint would differ); original
  full/macro stages retain it. Prior forward and ablation paths strip
  stale profile. Three explicit composition controls demonstrate
  checked proofs under V133 routing, including guided macro stage on
  the scoped bound. Reward lookup is fixed during an individual run;
  no online reinforcement learning, causal advantage estimator or
  arbitrary action invention.

## Frozen exposed development experiment

Fixture v134_action_learning.json hashed before implementation.
Same eight-definition controlled grammar as V133. Retain V133 task
families and add wide named chain, wide scaled chain, joint named
goals, four-link named chain and wide wrong-middle chain. 30 training
tasks (60 traces), 15 validation tasks, 35 separate transfer cases
(29 positive, 6 negative). Distinct symbol/label variants for partitions;
five additional compositions from V133. All are exposed synthetic
development tests, not a blind external benchmark. Transfer measured
only after profile selection. Baseline and neutral both use full
V132 dispatch with primitive-cost priority, not V133's different
whole-problem reduced-grammar pilot schedule. Profile learning is
complementary to V133, not an isolated comparison to that schedule.

Training observations: 4,030 accepted candidate offers, 3,388
subsequently popped, 642 censored, 146 credited lineage events.
Context feature aggregation has 381 action buckets and 109 goal
buckets; distinct-source credited evidence and reward threshold yield
55 action rewards and 39 goal rewards in the selected strong_context
profile (action weight 3, goal weight 1, baseline pop every 4th).

| Validation candidate | Positives | Positive probes | All-case probes |
|---|---:|---:|---:|
| Baseline | 12/12 | 531 | 3094 |
| Neutral | 12/12 | 531 | 3094 |
| Action coarse | 12/12 | 427 | 2952 |
| Action context | 12/12 | 406 | 2932 |
| Joint coarse | 12/12 | 427 | 2952 |
| Joint context | 12/12 | 405 | 2932 |
| Strong context (selected) | 12/12 | 359 | 2873 |

| Fresh transfer | Baseline | Neutral | Selected |
|---|---:|---:|---:|
| Positive coverage | 29/29 | 29/29 | 29/29 |
| Positive charged probes | 1247 | 1247 | 951 |
| All charged probes | 6373 | 6373 | 5979 |
| Conservative objective probes | 14303 | 14303 | 14007 |
| Expanded states | 1757 | 1757 | 1688 |
| Completed-case expansions | 221 | 221 | 152 |
| Dispatch index/closure work | 15837 | 15837 | 15003 |
| Guidance action lookups | 0 | 0 | 6234 |
| Guidance goal lookups | 0 | 0 | 4597 |
| Checked primitive work / information | 200 / 66 | 200 / 66 | 200 / 66 |
| Negative budget-open / negative proofs | 6 / 0 | 6 / 0 | 6 / 0 |

Positive probe saving 23.7%; all-case actual probes reduction 6.2%.
Strong-context wins validation and is also the validation-selected
best learned candidate; separately exported best-learned transfer
column duplicates it, not an independent experiment. Neutral trace
has identical proof/search results to baseline, isolating guidance from
the mere addition of another queue. Four-link chain 243 -> 79 probes
on each held-out variant; wide named chain 31 -> 25; nested named
54 -> 41; late guard 39 -> 34. **Regression** joint shared scaled
proof 50 -> 116 despite same primitive proof cost; no retuning on
this transfer case. Six negatives remain budget-open in all modes.
No false proof. Goal/action lookup overhead, feature extraction, two
heaps, stale keys and proof checking are not counted as full search
probes; no runtime-speedup claim. No claim that all prior tasks become
solvable from credit. A status of no-plan/budget-open is not mathematical
refutation.

## Verification

216 unit tests (205 inherited +11 new); V125–V133 stored proof exports
replayed. New replay 60 training runs, 105 validation runs and 140
transfer runs (four columns include duplicated best learned/selected),
248 checked bundles and compiled lineages, 57 negative runs without
proof, 52,958 action events, 2,786 censored offers, 788 credited events,
8,537 base and 7,695 guided pops, plus three composed-policy runs.
Proof replay and exact counter/provenance/policy minimum reproduction
are separate from mathematical validity. Numerical capped regression
uses composed grammar (V133 routing + V134 guide): 48 done, 10 timeout,
2 error, all statuses and 48 completed values unchanged versus V133.
One timed-out partial value differs; see summary.json.

Reproduce:
```sh
PYTHONPATH=. python -m unittest discover -s tests
PYTHONPATH=.:tests python tests/action_experiment.py
PYTHONPATH=.:tests python tests/replay_action_experiment.py runs/v134_development/action_experiment.json
PSOLVE_GUIDED_GRAMMAR="$PWD/runs/v134_development/composed_grammar.json" PYTHONPATH=. python tests/small_regression.py > runs/v134_development/v134_small.json
PYTHONPATH=. python tests/summarize_action.py
```

## Next step

Develop joint-goal aware credit and uncertainty-sensitive search control.
Compare counterfactual branch/subgoal policies on the same predeclared
problem cases, discriminate successful lineage correlation from marginal
utility, use workload and contextual novelty to moderate reward strength,
and evaluate controlled interleaving/resumption without sacrificing
resource limits. Extend to more diverse external problem families and
richer scoped/multi-output learning. Current trace attribution and
features are developer-designed; no autonomous curriculum or learned
kernel changes.
