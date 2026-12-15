# Psolver V167 — state-conditioned preference synthesis

15 December 2026. Opt-in continuation of V166. G1/Charter 2c/2d, no G2. V166's untouched raw archive was published after explicit user approval, Git blob `8c4d359c299912855ff19aff5d001d53d6eefc63`, SHA-256 as in V166 report. V167 freeze `f3aeb2d372a65e7731547804368126190a2eb64f` before measurements; 98 inherited source blobs + nine prior inputs/scripts checked against exact V166 Git object IDs. Primary frozen execution completed without changes. No new mathematical worker. The research question is whether a quantitative state descriptor discovered from contrast measurements improves reasoning choices within one supplied context, rather than choosing a policy solely by context label.

## Mechanism, finite guarantee, and limits

Root decisions only (non-root uses V166 scoped policy). Eight supplied live state quantities: ground size, incumbent lower, checked upper, provisional upper, paid proxy, available remaining proxy net of holds, cap, offer count. Unit groups cardinality/work/menu count; positive size/cap/count. No problem name, action ID, fingerprint, future proof/result or measured winner encoded in the runtime descriptor. Candidate state expressions are field projections, pairwise differences within units (one canonical order), and division by positive same-unit columns. Midpoints of adjacent distinct observed expression values are exact rational candidate thresholds. Actual T evaluates each split on all strict-label descriptors; independently recheck literal rational evaluation. Each leaf must contain measurements from >=2 distinct problem labels (used only as a grouping constraint, not scored; two horizons of the same case do not count twice). This is coverage, not diversity of evidence within a problem or statistical support.

Each leaf uses exactly one of the 48 nominally admissible components inherited from V165, the same bounded single-key class for uniform baseline and both leaves. V165 checks nominal dependence, **not physical dimensions of the action quantities**. E.g. predicted gain is scaled in root offer generation and is not necessarily directly commensurate with projected upper or work. State predicate grammar does use supplied unit groups; action keys retain inherited permissive quantity arithmetic. This is a limitation, not an endorsement of the resulting numerical meanings.

Evaluate 48 scalar expressions on all actual measured pairs by T, with literal sign checks. For each distinct subset of comparisons, T selects the minimal (gap loss, equal-gap work loss, failed strict comparisons including ties, tied comparisons, syntax size, expression index). For a fixed split the lexicographic losses are additive across leaves, so independently minimizing each leaf and adding its four loss components yields minimal split loss; syntax and fixed tie indices select a canonical finite result. Cache repeated subset rankings, retain different concrete predicates even with identical training partition. Final T minimum over scored uniform and eligible depth-one trees; prefer no split at equal empirical loss, then total syntax and fixed expression/cut/leaf indices. Independent literal exhaustive enumeration cross-checks this selection. Not complete outside bounded grammar, no causal or predictive guarantee.

Name binds descriptor schema, threshold and one/two leaf definitions. Actual T tests guard, then typed T semantic minimizer set; literal checks. V163 tie fallback only within surviving set, explicitly logged. Both learned root arms use unguarded typed scalar scores, so same-data uniform control isolates state predicate; no change to V166 non-root. With state fixed and nominal ID renaming preserving all other offer fields, guard and scalar values unchanged, semantic minimizer set equivariant (not guarantee for singleton fallback or whole solver). Explicit obstruction diagnostics check identical full state and action profiles with strictly opposite requirements (or identical rows strict), plus V165 row-only cycle/equality. No future-value theorem.

## New acquisition evidence

Grid6, interval29, random160, hyper164 at 96,000 and 192,000 paid cap, node cap proportional (floor cap /64), fixed V163 continuation. First two nontrivial root menus, up to two actually offered alternatives in ascending ID order; retain cases with fewer alternatives. Baseline and each alternative full deterministic restart, accessible-state fingerprint checked, one forced actual action via T, same suffix policy. Independently verify final checked interval and literal witness where applicable. Bound objective width, then continuation paid proxy; equal outcome ties abstain. Four cases times two horizons = eight baselines; 28 alternate restarts = 36 runs. 16 captured menus, 13 distinct checkpoints with strict labels, 25 strict comparisons and 15 outcome ties. All prior V164/V166 measurements not reused in this new root learning. Their prior costs retained in previous reports; V166 remains non-root shared policy. Measured preferences conditional on V163 suffix, not arbitrary future strategy.

Full acquisition 4,839,034 paid proxy (including 98,114 duplicated-prefix units); independent external replay 1,681,824. Solve 17.089s, verify 5.032s; fingerprint 6,006,212 serialized bytes, .069s; term tasks 301. Actual paid work inclusive of all discarded trials, not CPU calibration. 48 scalar comparisons over 25 strict labels; 116 concrete thresholds, 71 eligible, 40 distinct eligible left partitions, 47 distinct subsets ranked incl. uniform, 2,256 leaf candidate evaluations, actual 212 T transitions incl. dedup, .658s learning, independent literal checks separate in wall time. Rule content hashes:

- Conditional `state_preference_e2a8f8933bbe53d635aea3861e83756ea32d09cf0fb5d56b4c77c421d570c981`.
- Uniform same-data `state_preference_15dbffe92ab295440d068d4f8c58161787825b48595ff5fb1196faec6485f9a5`.

Conditional rule:
```
if ground_size - lower <= 24:
    minimize predicted_upper - predicted_gain
else:
    minimize predicted_cost
```
Uniform rule: minimize predicted_gain + predicted_cost. All ascending. Empirical (gap loss, work loss, failed strict comparisons, ties) conditional (0,56,3,0), uniform (0,262,7,0). Thus the learned split improves finite training work-loss and strict fit, NOT gap-loss. No row-only strict obstruction or full-state collision found; no proof of necessity beyond finite grammar. No same-case state crossing in training: observed ground size minus lower is always grid6=25, interval29=18, random160=44, hyper164=23. Left interval29 + hyper164 (14 strict pairs, seven checkpoints); right grid6 + random160 (11 pairs, six checkpoints). Even with two horizons, the selected predicate splits problem cohorts rather than temporal states. This is a post-run exact diagnostic on archived descriptors, not evidence that the engine learned within-case applicability. Distinct minimum case counts did not solve this issue. The engine fitted a state expression, not a semantic explanation.

## Prospective solver transfer

Frozen names before transfer; eight tasks (six exposed, two deterministic fresh mixed-arity synthetics generated from frozen seeds). Standard paid cap 192000, 3000 nodes for all except extra-budget arm, same local limit 1000, worker and proof checker. Fresh167a 45 vertices pair .07 triple .012; fresh167b 50 vertices pair .10 triple .009. No teacher answer supplied. All intervals independently verified; exact only on equal endpoints. Extra-budget V166 allocates new acquisition paid proxy once, evenly 604,880 to first two cases and 604,879 to remaining six, plus base 192000, node cap floor cap/64. Total allocated 6,375,034 is exactly new training paid + eight standard caps, excludes meta/verification, not matched actual expenditure. Distinct allocation of acquisition vs solving, no general economic claim.

| Case | V166 | V167 | Uniform | V163 | Extra-budget V166 |
|---|---|---|---|---|---|
| grid7 | 14–14 | 14–14 | 14–14 | 14–14 | 14–14 |
| cap3 | 9–14 | 9–12 | 9–12 | 9–12 | 9–12 |
| coupled35 | 15–15 | 15–15 | 15–15 | 15–15 | 15–15 |
| random161 | 17–23 | 17–24 | 17–24 | 17–23 | 17–21 |
| random162 | 16–18 | 16–18 | 16–18 | 16–18 | 16–16 |
| mixed166 | 16–23 | 16–20 | 16–20 | 14–20 | 16–20 |
| fresh167a | 19–21 | 19–21 | 19–21 | 18–21 | 19–19 |
| fresh167b | 17–23 | 17–23 | 17–23 | 16–22 | 17–21 |

| Case | V166 paid | V167 paid | Uniform paid | V163 paid | Extra V166 paid |
|---|---:|---:|---:|---:|---:|
| grid7 | 188180 | 66040 | 58792 | 148808 | 214392 |
| cap3 | 191994 | 127758 | 112367 | 125753 | 796835 |
| coupled35 | 4264 | 4264 | 4264 | 4264 | 4264 |
| random161 | 149136 | 192000 | 192000 | 191968 | 796816 |
| random162 | 191983 | 191983 | 191983 | 191985 | 667410 |
| mixed166 | 187169 | 191993 | 191993 | 191978 | 796816 |
| fresh167a | 191956 | 191976 | 191976 | 191980 | 695980 |
| fresh167b | 192000 | 191992 | 191992 | 191944 | 796848 |
| TOTAL | 1296682 | 1158006 | 1135367 | 1238680 | 4769361 |

V167 vs V166: grid7 exact with 122,140 less paid; cap3 upper improves by two with 64,236 less paid; mixed166 upper improves by three at slight cost increase; random161 regresses in upper by one and pays more. Coupled35 solved before any decision. V167 and uniform produce identical checked intervals on **all eight**. Uniform pays 22,639 less (grid7 and cap3), no worse than conditional on any target by checked interval/paid proxy. V167 114 decisions, 22 left (all cap3), 92 right (all other decision-bearing workload cases); no runtime branch change within any transfer case. Two explicit tie-fallback calls. Uniform 109 decisions and two fallbacks. State rule did not show within-case adaptivity. V167 and uniform tie on fresh contrast below; no demonstrated advantage from state split. More training fit alone not useful evidence of transfer.

Standard paid totals as above; root nodes V166/V167/uniform/V163/extra V166 14,351 / 13,718 / 13,024 / 19,872 / 67,672. Decision occurrences 115 / 114 / 109 / 107 / 318; term tasks 101 / 202 / 85 / 58 / 111; solve wall seconds 2.962 / 3.165 / 3.002 / 4.440 / 10.890; verify .779 / 1.052 / 1.011 / 1.366 / 4.422; independent external proof replay proxy 361,314 / 336,640 / 336,640 / 460,928 / 2,094,760. Root cap controls do not include meta term work, timings or external verification. Total train+solve V167 postfit paid proxy 5,997,040 vs extra-budget V166 actual 4,769,361. Extra V166 gives intervals at least as tight on **all eight**, strictly tighter on random161, random162, fresh167a, fresh167b (two more exact proofs). Thus the measured training investment was not worthwhile on this small cohort even when proxy allocated fairly; extra spending on solver outperformed at lower actual cumulative paid proxy. No broad statistical claim; more transfer tasks could change amortization. Do not equate this heterogeneous cost proxy with wall time or universal efficiency.

## Prospective counterfactual contrast

Only after named policy freeze and all live solver transfer: independently measure fresh167a/b at standard cap under fixed V163 suffix. 9 full runs incl. seven interventions: paid 1,727,628; external replay 780,000; 26,776 duplicated prefix; solve 4.982s / verify 2.228s / fingerprint 1,406,164 bytes/ .013s; 69 term tasks. Eight strict comparisons, two equal-outcome ties. Neither model refit. Both empirical (0,40,2,0). All strict observations fall on right side (fresh residual cardinality 27 and 34 respectively); no prospective evidence about left branch in these contrast tests. Contrast labels are out-of-training synthetic cases, not independent blind mathematical benchmarks. Distinguish measured pair predictions under a prior continuation from actual solver transfers under learned continuation.

## Validation

Six new unit tests plus 141 inherited available selected tests = 147 passes; two historical fixture/import dependent tests named as exclusions. Full inherited suite/old archive verifier not run due partial workspace. Diagnostic 110 pair transpositions/disjoint recodings at 16 training checkpoint menus (including outcome ties), no guard or semantic minimizer-set mismatch, 90 T transitions with cached duplicates. Source and input freeze checks pass. Independent post-run audit: rechecked 85 mathematical certificates, 1314 actual decision records, all 48 candidate scalar signs and 116 predicate partitions (71 eligible), 2256 literal leaf rankings, 110 recoding trials, all 25 training and 8 contrast strict labels and frozen rank. Independently reproduced all 45 measurement runs (36 training + 9 contrast), exact accessible-state fingerprints, chosen predictions, checked cert contents and work. Additional independent proof replay 6,052,106 proxy, plus re-execution 6,566,662 paid / 2,461,824 external replay proxy; audit 53.332s wall.

Provenance: assistant supplied typed state descriptor, unit groups, grammar/depth/leaf limits, grouping coverage rule, training horizons/tasks, counterfactual sampling and objective, tie fallback and allocation control. The engine determined actual outcomes, admissible thresholds, support partition, best leaf keys, name, independent checked proof intervals and observed costs. Cohort split and cost interpretation are post-run assistant diagnoses, not internally certified causal explanations. No autonomous acquisition of new mathematical information at inference time; descriptors already accessible, training evidence costly.

## Replay and artifacts

The complete unchanged raw run archive is `runs/v167_development.tar.gz` (479 KiB, SHA-256 `b5e7a73e525294c635666403982b32ee20dcdf9105bb399a37d19800025ff80c`; local Git blob `8e8201a7f91564c9da28a54896d91d7e6efd79c8`). Internal manifest verified. V167 complete raw run archive is included in this branch with explicit user approval. Repository checkpoint includes frozen source, protocol, names, aggregate report and audit code/counts. With the raw archive available in `versions/V167/runs/`, replay from that version:

```
tar -xzf runs/v167_development.tar.gz
cd runs/v167_development && sha256sum -c MANIFEST.sha256 && cd ../..
sha256sum -c runs/v167_development/freeze_sha256.txt
PYTHONPATH=.:tests python tests/v167_replay.py --prefix-replay
PYTHONPATH=.:tests python -m unittest -v test_state_preferences
```

Primary rerun in fresh copy: `PYTHONPATH=.:tests python tests/v167_experiment.py`; modifies run output files. Full inherited fixture restore required for full suite.

## Next (V168) — force within-problem contrast and test predictive applicability

Do not expand the context labels or merely find another training fit. V167 yielded a state expression but it was a disguised cohort split. A rigorous next step is to obtain distinct decision states within the SAME problems, with systematic predeclared variations of checked gap/proof progress and available resources, comparing outcomes under fixed continuation. Require that a candidate separation has support on both sides **within each of multiple underlying problems**, and test the frozen selector on held-out problem trajectories with both sides represented. Learn predicates only if they improve independent validation vs same-data uniform; declare insufficient variation if no predicate satisfies conditions. In addition, audit predicted-gain scaling and unit consistency in the action grammar (do not infer semantic quantity equivalence from integer representation). Measure amortization and compare against allocated-budget solving control; consider targeted measurement bounded by value of information only after robust within-case distinction. Explicit report if data do not identify any useful applicability condition. This is more fundamental than additional handcrafted context names.

## NOT IMPLEMENTED

- No autonomous generation/discovery of state fields, units, admissibility constraints or role semantics; no causal identification, independent within-case contrast that crosses the selected guard, or valid theorem on necessary information. One threshold, one key per leaf, no deeper trees or relation learning. Action dimension consistency not imposed.
- No reliable state-dependent transfer benefit or acquisition cost benefit; no adaptive/online purchase, calibration, statistically supported independent blind evaluation, universal solver equivariance, G2/weak Qwen amplification, new math worker or resolution of all bounds.
- Full historical verifier and comprehensive inherited tests remain unrun. Preserve frozen negative results. Draft opt-in checkpoint, no merge or tag.
