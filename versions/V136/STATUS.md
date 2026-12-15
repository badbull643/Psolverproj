# V136 · Exact-state counterfactual decisions and experiment cost

15 December 2026. Standalone development checkpoint derived from V135.
Historical status: runs/v136_development/V135_STATUS.md. No new
inference rule, altered assumptions or changed numerical encodings.

## Implementation

- **Same decision state, not just same problem.** Capture the first
  eligible actual pop at or after expansion 2, before expanding a
  pending goal, with at least one distinct resolved alternative.
  Snapshot includes actual current state/choices/bindings, ancestor
  identities, exact base/guided heap ordering and stale entries,
  active/seen states, gain/event/trace data, archive and concrete facts,
  call linkage, register dependency sets, indices, direct request
  cache, dispatch counter/cache/index state, resource counts and original
  limits. Export canonical data with digest. The original descriptor
  plus witness identifies the checkpoint; digest alone is not authority.
- **Replay-addressed restoration.** Reconstruct each prefix separately
  under the original V135 descriptor, compare canonical snapshot bytes,
  then execute one pending selection (incumbent or joint-ranked distinct
  alternative). An inconsistent snapshot, even with recomputed digest,
  is rejected. Branches share no mutable bindings or proof catalogue.
  There is no raw untrusted state deserialization or cheap direct
  in-memory resumable frontier. All returned bundles undergo original
  context proof replay.
- **Equal bounded continuation.** Each branch receives up to 128
  additional main trials, 128 guard trials, 96 generated states, 64
  archive nodes, 48 expansions, intersected with original remaining
  caps. A just-popped decision state counts as the first continuation
  expansion; no fresh leaf catalogue inside the continuation. Search
  resumes prior ordering after exactly one decision selection. A live
  experimental profile may override that one goal choice on a base pop;
  original accepted-frontier pop schedule remains unchanged.
- **Decision credit and experiment cost.** Efficiency credit only if
  both branches prove the original target tuple and equal checked
  primitive work and information. Compare continuation main+guard+leaf
  probes, with equal exact prefix. Ordinary finite minimum and witness
  select the cheaper measured continuation only on comparable pairs. Missing/different-cost proof pairs
  are incomparable, not refutations. Record costs of complete capture
  run, both independent replay prefixes and continuations. Record
  conditional amortization ceil(total probe charge / positive measured
  local savings). This intentionally charges the offline experimental
  workflow; not a model of an optimal online fork or a claim of expected
  future payoff. Measured search probes exclude serialization, index,
  optimizer, certificate replay, memory and elapsed-time overhead.
- **Self-applied control selection.** Optional agenda_decision_profile_v1
  wrapper of archived V135 profile, one selection maximum, unknown
  route abstention. Train on exact paired decisions; gates require >=2
  distinct winning original contexts, no loss/incomparable result and
  no unexpected negative-control proof. Four candidates: incumbent,
  unconditional switch control, coarse and context gates. Ordinary
  dom_decision_policies minimum and existential witness select by
  disjoint validation. No transfer tuning or online probe purchase.

## Frozen exposed primary experiment

tests/fixtures/v136_decision_experiment.json hashed before implementation.
18 training tasks (14 positive, 4 negative), 9 validation (7 positive,
2 negative), 22 transfer (18 positive, 4 negative). Distinct symbol and
label variants of developer-authored families from previous stages.
Not a blind independent benchmark.

| Exact-state pairs | Training | Transfer |
|---|---:|---:|
| Checkpoints reached | 18 | 22 |
| Equal checked-cost compared | 14 | 18 |
| Alternative wins | 0 | 1 |
| Alternative losses | 14 | 17 |
| Ties | 0 | 0 |
| Incomparable | 4 | 4 |
| Net continuation probe saving | -44 | -84 |
| Complete capture probes | 4536 | 4732 |
| Both reconstructed branches' probes | 2944 | 3376 |
| Ideal local positive savings | 0 | 5 |

No training routes admitted. Validation selected incumbent (identical
to V135) with 421 positive probes vs 443 always-switch. All 7 positives
and 2 open negatives preserved. Transfer:

| Strategy | Positive covers | Positive probes | All probes |
|---|---:|---:|---:|
| V135 | 18/18 | 1038 | 4732 |
| V136 unconditional switch | 18/18 | 1122 | 4744 |
| V136 gates (empty) / selected incumbent | 18/18 | 1038 | 4732 |

All 4 negatives remain budget-open. Proof work/information 195/57
unchanged. No improvement in transfer probe counts for selected mode.
Unconditional switch worsens positive probes by 8.1%. One transfer
case (late_guard) gives a local 39 -> 34 probe improvement (same
prefix), but buying the offline experiment costs 112 probes, requiring
23 repetitions of an identical 5-probe saving to break even under
that conservative accounting. No single purchase broke even. Unresolved
negative-run actual probes cannot earn credit simply by stopping early.

## Supplementary later-decision diagnostic (not training)

After primary results were observed, separately fixed the later
thresholds 4, 8 and 16 with nine new structural variants (27 requested
checkpoints), before executing that diagnostic. 14 reached, 13 were not
reached; 8 comparable (0 wins, 5 losses, 3 ties), 6 incomparable.
Net -32 continuation probes; full capture 6804 and paired replay 3359.
No positive savings; no modification to the main prior, features, gate
or validation winner. This is exposed post-primary exploratory
evidence, not an independent pre-registered confirmation.

## Interpretation

The implementation establishes controlled decision-level experiments and
operational costs; it does not establish beneficial local policy
learning on these cases. V135's incumbent dominates the selected
structural alternative in most comparisons. This is evidence against
indiscriminate experimenting at easy early states or treating shared
variables as sufficient causal utility. It is not evidence that no
later decision or other experiment could improve search. The selected
profile leaves the incumbent unchanged while exposing the new
experiment mechanism for future work.

## Verification and reproducibility

237 unit tests (226 inherited and 11 new). All archived V125–V135
experiments replayed, including V135's 764 checked bundles.
Deterministic replay of
18 training captures, 22 transfer captures, 27 later capture attempts,
54 reached exact checkpoints, 108 independently reconstructed
continuations, 36 validation and 132 transfer policy runs, 269 checked
bundles, 74 negative runs without proof and three composed V133+V136
controls. All 54 checkpoints have concrete binding entries, checked
archive nodes and guard-cache entries; 35 have multiple active states,
24 guided heap states, maximum active queue 29 and latest reached pop
17. Snapshot authenticity requires exact deterministic reconstruction;
the proof bundle checker remains separate. Numerical composed-grammar
regression: 48 done / 10 timeout / 2 errors unchanged from V135;
48 completed values agree. One O07 cap4 timed-out partial differs
and is nondecisive.

From extracted versions/V136:

```sh
PYTHONPATH=.:tests python -m unittest discover -s tests
PYTHONPATH=.:tests python tests/decision_experiment.py
PYTHONPATH=.:tests python tests/later_decisions.py
PYTHONPATH=.:tests python tests/replay_decision_experiment.py runs/v136_development/decision_experiment.json
PSOLVE_GUIDED_GRAMMAR="$PWD/runs/v136_development/composed_grammar.json" PYTHONPATH=. python tests/small_regression.py
sha256sum -c runs/v136_development/FROZEN_SHA256.txt
```

## Next

Build efficient persistent frontier forking and reuse of verified
branch prefixes, then learn to identify decisions where alternatives
could change binding/support information enough to justify the
experiment cost. Rank experiments by predicted useful information and
amortized search benefit, compare against no experiment, and let
the solver select informative problem contexts. Include competing
action priority and multi-goal plan alternatives, broader cases and
separate test of search throughput. No kernel change.
