# V135 · Paired search interventions and uncertainty-gated joint control

15 December 2026. Standalone development checkpoint derived from V134.
Prior status: runs/v135_development/V134_STATUS.md. All proof rules,
original problem encodings and previous policy descriptors remain intact.

## Implementation

- **Counterfactual policy-level comparisons.** For each original training
  task run six deterministic controls with the exact same grammar,
  primitive cost priority, available roots, targets and resource envelope:
  unguided baseline, action only, learned goal only, combined V134-style
  lineage, structural joint-goal only, and structural joint plus action.
  The lineage tables come exclusively from two traced baseline priorities
  per training task. Each run starts anew; no proof, leaf catalogue or
  search state is imported from another run. Effects count wins/losses by
  checked outcome (coverage, work, information, charged probes); failure
  to prove is not falsity. Two budget-open outcomes receive identical full
  envelope charges, even if one terminated sooner. Equal-cost checked
  proof pairs additionally record the actual probe difference. Factorial
  contrast compares combined savings to sum of separate savings only on
  equal-cost checked quadruples. Policy-level intervention, not causal
  credit to a specific edge or branch at an identical frontier snapshot.
- **Joint obligation order.** On guided pops, compare pending goals using
  unresolved meta count minus capped number of shared metas, exact
  duplicate goals and shared free-symbol overlap as tie-breaking signals.
  Still use original constrainedness and deterministic tie-breaks. No
  logic is pruned on these scores. All legality, proof expansion and
  optimization remain unchanged. Every fourth accepted frontier pop uses
  the original ordering, not an independent baseline run.
- **Uncertainty gate.** Aggregate paired results by single/coupled/
  independent goal class, or refined target shape, interaction edge
  count, available root tags and capped root/target counts. Route a mode
  only when it has wins in >=2 distinct training contexts, zero observed
  losses and no unexpected proof of a declared negative control. Unknown
  keys default to baseline. Threshold is evidence gating, not calibrated
  uncertainty or proof of future non-regression. Gates use training
  outcomes from the same tasks used to fit lineage tables; independent
  validation chooses the policy, and no transfer observations enter fit.
- **Self-application.** Eight policy candidates (six fixed modes, coarse
  and refined gates) represented by the ordinary dom_joint_policies
  domain. Ordinary lexicographic minimum and existential witness select
  a validation winner; criterion prioritizes negative safety, coverage,
  open negatives, checked work/information, conservative probe charge
  and recorded expansion/index work. Canonical nested V134 profiles and
  grammar fingerprints validated. Optional via existing Grammar field
  and PSOLVE_GUIDED_GRAMMAR. Composition with V133 retains full/macro
  profiles and strips incompatible reduced pilots.

## Predeclared exposed evaluation

Fixture tests/fixtures/v135_joint_credit.json hashed before implementation.
40 train contexts (32 positive, 8 negative), 20 validation (16 positive,
4 negative), 46 transfer (38 positive, 8 negative). V134 families plus
shared scaled, independent chains, forks, joint wrong-middle, three
shared targets and an additional independent scaled transfer. All
synthetic developer-designed families; not a blind independent benchmark.
Distinct term/binder/label contexts. Training: 80 traced runs,
240 paired interventions. Validation: 160 runs. Transfer: 460 runs
(includes duplicate selected column and archived fixed V134 control).

Training matched equal-cost checked quadruples: 32. Action-only saves
442 probes vs baseline (10 wins / 0 losses); learned goal-only costs 236
extra (0 wins / 6 losses); structural joint-only costs 636 extra
(0 wins / 12 losses). Combined lineage vs action alone saves 10 net
(2 wins / 2 losses). Factorial contrast +246 probes of nonadditive
savings (4 positive, 0 negative, 28 neutral). This is a measured
interaction of control policies in the declared grammar, not evidence
that every subgoal ordering is beneficial.

| Validation | Positives | Positive probes | All probes |
|---|---:|---:|---:|
| Baseline | 16/16 | 852 | 4472 |
| Action | 16/16 | 631 | 4189 |
| Goal | 16/16 | 970 | 4601 |
| Lineage | 16/16 | 626 | 4193 |
| Joint only | 16/16 | 1170 | 5386 |
| Joint + action | 16/16 | 631 | 4755 |
| Gated coarse | 16/16 | 626 | 4184 |
| Gated context (selected) | 16/16 | 625 | 4220 |

All four negatives remain open, so the selection objective charges
the full unresolved envelope rather than preferring smaller consumed
negative-run probes. Gated context wins by one completed-case probe
over coarse; do not overstate this small validation difference.

| Transfer | Positives | Positive probes | All probes |
|---|---:|---:|---:|
| Baseline | 38/38 | 1942 | 9182 |
| Archived V134 profile | 38/38 | 2146 | 9288 |
| Action | 38/38 | 1503 | 8619 |
| Goal | 38/38 | 2225 | 9487 |
| Lineage | 38/38 | 1538 | 8672 |
| Joint only | 38/38 | 2586 | 11018 |
| Joint + action | 38/38 | 1503 | 9751 |
| Gated coarse | 38/38 | 1538 | 8654 |
| Gated context (selected) | 38/38 | 1488 | 8678 |

Positive probes -23.4% vs baseline, -30.7% vs archived V134 on this
expanded suite, -1.0% vs newly fitted fixed action-only. All-case
charged probes -5.5% vs baseline, -6.6% vs archived V134; fixed action
uses fewer actual all-case probes because some negatives consume less
budget (all remain unresolved). Selected work/information totals
304/98 unchanged; no case increases positive charged probes vs baseline
(check per-case summary). 34/46 baseline abstentions, 10 action routes,
2 lineage routes. **No structural joint heuristic selected.** On both
three-shared variants, V134 354 -> V135 83 (baseline 101); original
joint_shared 116 -> 50 (baseline 50); independent scaled 119 -> 53
(baseline 53). Conversely, abstaining on unseen nested and late guard
forgoes V134 savings (41 -> 54 and 34 -> 39). The new learned table was
fit using more families than V134; difference against archived V134
combines extra training and selective routing. Compare same-fit fixed
action and lineage controls to isolate routing contributions.

All eight negative controls remain budget-open in every mode, no
checked proof of a declared negative. The new overlap heuristic on its
own worsened search; action+joint ties action-only positive probes but
uses more negative-case probes. Empirical interaction supports treating
actions and goal order jointly, not automatically adopting shared-symbol
heuristics. Measured lookups in selected transfer: 2156 action, 42 goal,
0 joint, versus V134 9507 and 6294. Feature extraction, pairwise overlap,
heap/trace and upfront training cost are not included in charged probes.
No elapsed-time or generalization guarantee.

## Verification and reproduction

226 unit tests (216 inherited plus 10 new) passed. V135 deterministic
replay reproduced 80 training traces, 240 paired runs, 160 validation
runs and 460 transfer runs: 764 checked bundles, 176 negative runs with
no proof, 4,830 joint reorders, 5,065 learned goal reorders and three
V133+V135 composition controls. All stored
V125–V134 proof experiments replay under the changed code, including
the original V134 action-guidance traces and fallback/composition.
The same small numerical regression configured with the V133+V135
composed grammar: 48 done, 10 timeout, 2 error, all 48 completed values
agree with V134. O07 cap4 timed-out partial changed; it is not decisive.
No full-budget numerical improvement or broader solver coverage claim.

Run from extracted versions/V135:

```sh
PYTHONPATH=.:tests python -m unittest discover -s tests
PYTHONPATH=.:tests python tests/joint_experiment.py
PYTHONPATH=.:tests python tests/replay_joint_experiment.py runs/v135_development/joint_experiment.json
PSOLVE_GUIDED_GRAMMAR="$PWD/runs/v135_development/composed_grammar.json" PYTHONPATH=. python tests/small_regression.py
sha256sum -c runs/v135_development/FROZEN_SHA256.txt
```

## Next

Construct exact-state counterfactual decision experiments and
information-aware joint subgoal plans: start from portable validated
frontier snapshots, compare actual competing pending selections/
branch orders under allocated budgets, preserve branch-local bindings,
catalogue and proof support. Learn from genuine alternative outcomes,
including unresolved comparisons. Introduce cost/benefit of conducting
the experiment itself and candidate informative task generation;
expand beyond synthetic order-ring cases. No kernel modification.
