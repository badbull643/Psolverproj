# V137 · Live forks and cost-aware experiment acquisition

15 December 2026. Standalone development checkpoint derived from V136.
Historical status: runs/v137_development/V136_STATUS.md. No new logical
inference rule or changes to numerical encodings.

## Implementation

- Trusted in-process continuation frame at the actual popped decision.
  Copy mutable search containers, states/bindings, register/index
  catalogues, dispatcher/guard cache/counters and history; share immutable
  certified terms, proof steps, context and grammar. Resume the same pop
  without repeating the already executed scheduling or leaf construction.
  After every fork the entire canonical original decision snapshot must
  remain unchanged. This is explicit container copying, not an O(1)
  persistent frontier or an arbitrary portable-state loader.
- Check each completed branch's primitive bundle against the original
  context, targets, available assumptions and grammar. Choose among
  complete branches by ordinary finite minimum/witness (work,
  information, continuation probes, stable index). Return the checked
  winning result directly, rather than running its decision again.
  A fork's incomplete result cannot justify a proof or refutation.
- Online purchase charges the original prefix once, every pilot's
  continuation, and (if no complete branch) the incumbent continuation
  under reduced caps. Trial/guard/state/node quotas intersect one half
  of remaining resources, with expansion quota 48. The original remains
  untouched until an adoption or explicit reduction of its caps.
  No incomplete pilot cache or partial proof is merged.
- Diagnostic mode reproduces the two full V136 counterfactuals with
  independent branch budgets (offline; not an online single envelope).
  Online candidates: skip; always two pilots; structural screen
  then two pilots; learned coarse gate then two; single alternative
  pilot; context gate then single alternative pilot. Each acts at most
  once at the first eligible distinct pending goal choice, pop >=2.
- Cheap screen counts shared unresolved bindings and upper bounds
  from rigid fact/definition-output masks, with feature checks logged.
  It does not perform unification or establish actual information gain.
  For a route, require equal verified proof work and information, >=2
  distinct winning training contexts, no observed losses, no incomparable
  outcomes and no negative-control proofs. Unknown routes abstain.
- Final policy is an ordinary finite minimum/witness over validation
  objective rows (negative proofs, missing coverage, budget-open
  negatives, checked work/information, charged probes with conservative
  full-envelope charge for unresolved runs, experiment count, screen
  checks). Explicit validated runner `psolve.fork.run_policy`; not the
  default Agenda or a new Grammar.action_guidance profile.

## Historical equivalence

All 67 archived V136 capture attempts, 54 reached checkpoints, 108
continuations matched canonical snapshots, baseline reports and branch
records exactly, including later thresholds. Offline replay-equivalent
probe cost 25,751 -> 23,583 by eliminating 2,168 repeated-prefix probes
(8.42%). Original captures cost 16,072 in both. A separate structural
copy log counts 668 heap entries, 564 distinct states, 2,396 binding
entries, 358 historical rows, 766 proof registers and 5,206 index entries
across all forks; counts are not comprehensive elapsed-time estimates.

## Frozen acquisition study

Primary fixture frozen before implementation; single-pilot candidate
extension frozen after engineering smoke and before primary measurement.
20 training tasks (16 positive/4 negative), 10 validation (8/2), 24
transfer (20/4, including four extra structural families). All are
exposed synthetic tasks with distinct context symbols across partitions.
Training uses skip, two-pilot and single-pilot runs. Coarse two-pilot
gate learns no routes; context single-pilot gate learns one route
(late_guard family). No transfer result used for gate fitting or
selection. All six candidates cover every positive and produce no
negative-control proof; all negatives remain unresolved_budget rather
than certified false. Validation work/information 89/25; transfer 209/61.

| Policy | Validation objective probes | Transfer positive probes | Transfer actual probes | Transfer objective probes | Transfer experiments/adopt/fallback |
|---|---:|---:|---:|---:|---:|
| Skip | 4812 | 1083 | 4777 | 9787 | 0/0/0 |
| Always two pilots | 5194 | 2015 | 4965 | 10719 | 23/19/4 |
| Screen | 4919 | 1297 | 4371 | 10001 | 6/4/2 |
| Gated two pilots | 4812 | 1083 | 4777 | 9787 | 0/0/0 |
| Single trial | 4829 | 1162 | 4726 | 9866 | 23/19/4 |
| Gated single trial (selected) | 4807 | 1073 | 4767 | 9777 | 2/2/0 |

Validation saving 5 probes, transfer 10 (39 -> 34 on each of two
late_guard contexts, no losses), same checked costs and coverage.
Transfer objective saving 10/9787; positive-only saving 10/1083 (0.92%).
Screen check count 394 on transfer for each non-skip mode. No claim of
overall CPU/wall-time improvement: cloning, structural features,
deterministic snapshots, optimizer and checker overhead not included
in the main+guard+leaf probe metric. Training price not amortized.
Lower actual probes in unresolved negative runs do not earn objective
credit; they may reflect earlier exhaustion. Structural screen alone
does not reliably predict net benefit and blindly running pilots hurts.

## Verification

247 tests (237 inherited, 10 new) passed. All archived V125–V136
experiments replayed, including 764 checked V135 bundles and 269 V136
bundles. V137 deterministic re-execution independently verified 67
historical captures, 60 training, 60 validation, 144 transfer, and 24
exported-policy runs, with 481 checked report occurrences (including
selected/original duplicates) and 48 negative study runs without a proof.
See replay logs in runs/v137_development.
Numerical composed-grammar control (unchanged V136 grammar, 2s per
evaluation): 49 done / 9 timeouts / 2 errors versus V136 48/10/2.
All 48 commonly completed values agree; C11 cap4 additionally completes
with value 4 (previous timed-out partial also 4); O07 cap4 timed-out
partial differs. Timing-sensitive, not evidence of numeric speedup.

From extracted versions/V137:

```sh
PYTHONPATH=.:tests python -m unittest discover -s tests
PYTHONPATH=.:tests python tests/fork_experiment.py
PYTHONPATH=.:tests python tests/replay_fork_experiment.py
PSOLVE_GUIDED_GRAMMAR="$PWD/runs/v136_development/composed_grammar.json" PYTHONPATH=. python tests/small_regression.py
sha256sum -c runs/v137_development/FROZEN_SHA256.txt
```

## Next

Improve the choice of *where* to experiment, not merely which alternative
to fund at the first eligible decision. Measure binding/support
contraction and frontier redundancy from cheap structural bounds;
compare multiple candidate sites and action-order/multi-goal-plan
interventions under one budget. Use an adaptive sequential trial that
can terminate early or defer, with counterfactual cost including copy,
screen, checker and wall-clock overhead. Develop sharing/persistent
data structures and safe reuse of verified partial progress. Broader
independent structurally different tasks, uncertainty calibration and
integration with ordinary staged control remain open. No kernel change.
