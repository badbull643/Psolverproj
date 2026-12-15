# V168 — within-trajectory, dimension-consistent preferences

**Result: genuine training-stage distinction, empirical applicability gate rejects it. No overall solver improvement.**
V167 archive now uploaded on its branch (explicit user authorization). V168 sits on that archive checkpoint. No main update, no merge or tag.

## Frozen protocol and acquisition

Original source freeze 455cec8c0a2932cfddcbdabdcfdd6f52c8054ea6; harness failed before recording any baseline because its band() collided with inherited cost predictor band(n). Failure log, protocol and original freeze manifest retained. Technical rename only, refrozen 724a7c3b5aae28d3a879cb96c4a0fa6438b9fd6c. Verified 219 local frozen files against exact Git blob hashes; local SHA256 manifest passes. No outcome-guided change. See V168_PROTOCOL.md.
One 192000 horizon per underlying case, first nontrivial root offer set in each encumbered work quarter. All 20 captured training menus across five cases, 17 with strict pairs. No action ID as numeric feature. 30/48 action expressions pass dimension compatibility; 18 excluded. Formal independent action column scale invariance, not semantic calibration of gain or whole-solver invariance.

| Measurement | Baselines + forks | Strict pairs | Ties | Paid proxy | Independent replay proxy | Duplicated prefix proxy |
|---|---:|---:|---:|---:|---:|---:|
| Training | 31 (26 forks) | 25 | 7 | 5,339,569 | 2,015,472 | 988,139 |
| Validation | 17 (14 forks) | 14 | 2 | 3,263,549 | 1,535,872 | 495,150 |
| Post-transfer contrast | 11 (9 forks) | 6 | 4 | 2,111,866 | 989,664 | 327,409 |

Exhaustive finite learner evaluated 30 components, 190 exact midpoint predicates, 111 eligible (52 distinct eligible partitions), 81 ranked subsets and 2430 literal-cross-checked leaf candidates. 302 T transitions, 1.027s acquisition wall; no exact state/profile preference collision in observed labels. Candidate uses lower - provisional_upper <= -19/2 (integer provisional gap >=10): minimize estimated work; otherwise minimize gain/work. Uniform minimizes gain/work. This is literally minimization, not a claim that low predicted gain is inherently desirable. Candidate training support crossing grid6, hyper164, random160; left/right strict pair counts 7/18. Training loss (gap regret, equal-width work regret, missed strict, tied strict) candidate (0,176,5,0), uniform (0,1449,8,0).

## Validation gate — retained negative result

Three fresh validation cases; 14 strict pairs, 2 ties. Candidate (0,0,0,0), uniform (3,0,2,0); no case gap regression, but only fresh168b crosses the threshold among strict pairs (3 left, 11 right). **Rejected** solely for insufficient validation crossings (requires two); deploy same-data uniform unchanged. No refit. Candidate name retained as diagnostic. Held-out post-transfer contrast: 6 strict, 4 ties, candidate/uniform/deployed each (0,100,4,0); only fresh168e crosses (1/5 strict pairs). No demonstrated independent state-dependent advantage.

## Live transfer results

All intervals independently checked. Work proxy in parentheses. All old cases exposed; fresh synthetics not statistically independent blind G1/G2 benchmark. V168-deployed, uniform and V166 have identical paid work and checked intervals on all seven.

| Case | V163 | V166 | V168 / uniform | Candidate | Extra-budget V166 |
|---|---:|---:|---:|---:|---:|
| cap3 | 9–12 (125,753) | 9–14 (191,994) | 9–14 (191,994) | 9–14 (191,994) | 9–11 (1,420,993) |
| fresh168d | 16–20 (191,984) | 18–23 (191,988) | 18–23 (191,988) | 18–23 (191,988) | 18–18 (1,294,928) |
| fresh168e | 17–23 (191,966) | 19–24 (191,938) | 19–24 (191,938) | 19–24 (191,938) | 19–21 (1,420,963) |
| grid7 | 14–14 (148,808) | 14–14 (188,180) | 14–14 (188,180) | 14–14 (154,344) | 14–14 (214,392) |
| mixed166 | 14–20 (191,978) | 16–23 (187,169) | 16–23 (187,169) | 16–23 (187,169) | 16–18 (1,420,991) |
| random161 | 17–23 (191,968) | 17–23 (149,136) | 17–23 (149,136) | 17–24 (192,000) | 17–20 (1,420,960) |
| random162 | 16–18 (191,985) | 16–18 (191,983) | 16–18 (191,983) | 16–18 (191,983) | 16–16 (667,410) |

| Arm | Total width | Exact | Total allocated proxy | Total paid | External certificate replay proxy |
|---|---:|---:|---:|---:|---:|
| V163 | 27 | 1 | 1,344,000 | 1,234,442 | 459,296 |
| V166 | 30 | 1 | 1,344,000 | 1,292,388 | 351,202 |
| V168 | 30 | 1 | 1,344,000 | 1,292,388 | 351,202 |
| uniform | 30 | 1 | 1,344,000 | 1,292,388 | 351,202 |
| candidate | 31 | 1 | 1,344,000 | 1,301,416 | 344,256 |
| extra_budget_V166 | 9 | 3 | 9,947,118 | 7,860,637 | 3,602,472 |

Candidate has both actual root branches in grid7, mixed166 and fresh168e; grid7 pays 33,836 less, but random161 pays 42,864 more and upper worsens 23→24. Net paid +9,028 and residual width +1 vs uniform. Validation improvement did not translate into a live transfer advantage. V168 deployment matches V166; V163 aggregate width 27 vs 30 (note partially incomparable intervals). Extra-budget V166 allocates 9,947,118 = 7×192000 + 8,603,118 paid train+validation; all seven intervals contained in or equal to V168, six tighter, two more exact. Pays 7,860,637 vs 9,895,506 train+validation+deployed (difference 2,034,869). Separate external certificate replay, post-transfer contrast and T/CPU costs not in allocated control; charging those makes acquisition cost larger. Trial is not an amortized lifetime comparison.

99 training menu diagnostic tests (79 nominal recodings, 20 independent gain/work/upper scales (3,7,11)), zero failures, 119 T transitions; state held fixed. All admitted comparison signs checked at each scale, not whole-solver equivariance.

## Provenance and limitations

Assistant supplies typed state descriptor and units, horizon/quarter/alternate sampling, problem sets, dimensions and finite grammar, objective and two-crossing validation gate, fallback and cost control. Engine determines actual measured outcomes, finite threshold/key optimum, named candidate, crossing support and rejection, proof intervals and work. This is a supported conditional rule in training, not a theorem of causal necessity, calibrated gain, generalization, global optimality or new mathematical reasoning capacity. No acquired new proof operation, online information acquisition, self-generated features, autonomous unit semantics, G2 weak-Qwen evaluation, blind result, or positive cost benefit. No claim of full original 7,537-file verifier or full inherited suite from partial workspace; leave draft and retain failures.

## Next — V169: measure only the decision-relevant missing information

Do not relax the validation gate, add arbitrary state variables, or refit on validation/test data. Freeze V168 candidate and uniform as competing hypotheses, test a prospective targeted measurement system with an explicit cost cap. Only purchase contrasts where both sides can be reached and their actual semantic minimizer sets differ, account for all failed searches for crossing states, and stop when sufficient independent support or budget exhaustion is recorded. Compare against predeclared band sampling and direct-solving at matched allocated cost. Treat missing crossing support as an explicit information obstruction, not evidence of applicability. Because candidate loses live, require independent live benefit (and cost amortization) before deployment. If no robust benefit, preserve the negative result and shift toward intrinsic proof/evidence selection rather than more expensive retrospective policy fitting.

## Validation and reproduction

153 selected unit tests pass (six new, 147 previously available selected tests); exclude the two historical fixture-dependent tests expressly in selected_regression.py. Independent post-run audit rederived all labels, all admitted component signs, 190 predicate partitions, 2430 leaf rankings, candidate/uniform names and gate, all recorded decision policies, all 99 recoding/scaling diagnostic trials, and every certificate. All 59 measured baselines/forks independently rerun with exact decision records, certificate contents, prefix fingerprints and paid proxy; extra replay 10,714,984 paid + 4,541,008 external proof replay proxy; 10,000,638 independent proof verification proxy; wall 80.600s. See replay_summary.json. Initial harness failure retained and report does not hide it.

## Raw materials

Complete raw archive `runs/v168_development.tar.gz` (669616 bytes, SHA256 `9efb51b582060160146a56bacffd3d75dc0b60fa9913940602fae0788bc1acdc`, Git blob `9cee07be11776977be5618c4ed5cb5896b5ad226`), included with explicit user approval. Internal manifest verified. Raw V167 archive likewise included on its parent branch at `versions/V167/runs/v167_development.tar.gz`. V168 includes actual frozen names, validation gate, replay counts, protocol and replay source. Replay from versions/V168:

```
tar -xzf runs/v168_development.tar.gz
(cd runs/v168_development && sha256sum -c MANIFEST.sha256)
sha256sum -c runs/v168_development/freeze_sha256.txt
PYTHONPATH=.:tests python tests/v168_replay.py --prefix-replay
PYTHONPATH=.:tests python runs/v168_development/selected_regression.py
```

Primary run `PYTHONPATH=.:tests python tests/v168_experiment.py` in a fresh copy (overwrites measured outputs). Independent audit checked 101 certificates and 1890 recorded decisions. No full historical verifier claim.
