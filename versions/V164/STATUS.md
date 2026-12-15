# Psolver V164 — measured counterfactual evidence value

15 December 2026. Opt-in development continuation of V163, advances G1 and Charter 2c/2d, no G2. Daniel's necessary-information, elementary operations, certified failures, self-application, abstraction as objects, and typed naming ideas motivate this step. Frozen source/protocol: `3a58ccbd1392bd16769df1520a9919054c804b46`; result/audit commit follows. All 95 inherited V163 source blobs checked against exact GitHub object IDs. Frozen V164 solver/test/protocol hashes preserved in `runs/v164_development/freeze_sha256.txt`.

## Question and mechanism

V163 inferred a policy fitting a hand-written teacher's choices. V164 asks whether the engine can infer useful reasoning choices from **checked effects of interventions**. A fixed V163 continuation policy runs the actual inherited root algorithm. At the first two nontrivial root offers, restart the identical problem, reproduce its action prefix and fingerprint the task/ledger/proof/frontier state, force one alternative actually offered (T task), then continue unchanged to the fixed cap. All actual full restart work is charged: no free prefix or discarded branch. The generator is deterministically reconstructed, not cloned or serialized. Fingerprints bind the complete accessible task state, live frontier heaps and seen sets, but not generator locals; equality is checked by deterministic replay. Independent final certificate replay and original literal witness checks precede comparing checked residual width, then continuation proxy. Tied outcomes yield no preference. Alternative sampling order, objective, caps and fingerprint adapter are supplied; no mathematical facts or teacher predictions are labels.

On the sampled observed pairs, evaluate the inherited V163 80-element scalar grammar using actual ordinary T tasks and exact independent scalar checks. Compose each one or two distinct components plus supplied row-ID tie-break (6400 candidates); one ordinary T minimum selects the lexicographically least empirical regret: total lost checked gap, lost equal-gap work, mistakes, syntax size, indices. An independent literal enumeration checks all candidates. The acquired named definition, not the teacher, dispatches real root, local and source tasks in the learned transfer arm. The proof checker is unchanged.

**Limited causal/soundness proposition:** If a deterministic solver with fixed input/configuration reconstructs an identical action prefix and all subsequent actions except the intervention use the same fixed policy, comparing independently verified final intervals and total continuation proxies isolates the effect of that one choice *under that suffix policy, horizon and accounting*. It does not estimate the globally optimal action, future utility under a different learned suffix, or counterfactual value under other budgets/distributions. Exact finite enumeration gives a minimum only within the supplied measured labels, grammar and empirical loss. Repeated pair comparisons at correlated prefixes are not independent samples.

## Training and acquisition

Exposed grid6, interval29, random160; 17 total independently checked training runs, 14 counterfactual interventions at six captured root states. All fingerprint checks passed. 18 strict measured pairs, seven tied pairs excluded. Example random160: forced lower-search at the first prefix achieved [17,23] versus V163 [16,23], with almost the same paid proxy; forced another cover reached [18,24]. These are verified intervals, not exact optima. Some grid6 actions changed work only; many ties.

Entire charged restart/continuation proxy: 2,870,728 (including baseline, every alternative, and 49,854 duplicated-prefix units), independent external proof-replay proxy 952,224; 8.567s solve and 2.167s external verification, fingerprinting 2,442,535 serialized bytes / 0.029s. Projection and learner overhead separate. These are not calibrated CPU units and not a matched total budget with baseline-only learning. 80 elementary candidates × 18 pairs (1440 component-pair evaluations); 6400 compositions × 18 pairs (115200 policy-pair evaluations), plus independent rechecks; 81 term transitions, 0.683s learning. No target optimum supplied.

The engine acquired the named rule `preference_87626a0f844bdeab3a344b6d23d27e12406c00ae1e1b2a910ef7b73197d403b0`, keys **(-id², predicted_gain)** ascending, then row ID. It fitted the provided objective, not the former score: empirical (gap loss, equal-gap work loss, mistakes) V163 = (8,1232,11), V164 = (0,1262,5). All mistakes remaining in V164 were equal-gap work comparisons. This finite training optimum is not even a good semantic policy, as shown below.

## Transfer — negative overall

Both arms used matched inherited proxy 192000, 3000 root branch nodes, node quantum 256 and local limit 1000. Direct checked literal projection, no representation synthesis. The V164 name frozen before transfer. Exposed development cases, plus the frozen deterministic new synthetic hypergraph control generated after source freeze (seed164, 36 vertices, 3-uniform conflicts). No independent blind or Qwen claim. V164-first, V163-second per target.

| Case | V163 verified | V164 verified | V163 paid | V164 paid | V163 nodes | V164 nodes |
|---|---|---|---:|---:|---:|---:|
| grid7 | 14–14 | 13–20 | 148808 | 191960 | 2585 | 2586 |
| cap3 | 9–12 | 9–12 | 125753 | 112367 | 2903 | 2492 |
| coupled35 | 15–15 | 15–15 | 4264 | 4264 | 31 | 31 |
| random161 | 17–23 | 17–23 | 191968 | 149136 | 2885 | 1989 |
| random162 | 16–18 | 16–18 | 191985 | 191983 | 2859 | 2125 |
| hyper164 | 13–20 | 14–20 | 191950 | 191952 | 2906 | 2294 |
| source cap2 | upper 6 | no bound (deferred) | 178 | 0 | 0 | 0 |

Cap3 and random161 use 13,386 and 42,832 less inherited proxy respectively at unchanged interval. Hyper164 improves the incumbent by one at essentially equal proxy, neither arm exact. Coupled35 initial pilot solves with **no** policy decisions. Grid7 loses exact solution and pays more; source cap2 declines the only offered acquisition. No general improvement. In particular larger training cost cannot be justified by these small transfer savings; do not treat equal-gap lower work on incomplete instances as globally superior solution ability. No statistical significance or wall-time superiority claimed.

## Why the failure matters: a concrete invariance violation

The experiment allows arithmetic on a numeric row identifier. The engine found a spurious correlation: descending absolute action ID, then ascending estimated gain. IDs have local identity/dispatch meaning, not mathematical magnitude. The trained rule exploits the coding, rather than evidence semantics. On the actual cold source-cap2 menu the stop offer is `(-2,0,1,9)`, and probe offer `(0,1,162,8)`, columns `(id,gain,cost,projected upper)`. V164 selects stop because -(-2)^2 < -(0)^2 even though the stop offers no expected gain. It acquires no checked bound. V163 chooses the probe and establishes upper 6.

**Post-run diagnostic (not a new training arm):** bijectively swap just the two IDs while retaining other row fields and map the returned action back to its original meaning. V164 changes the underlying action from stop (-2) to probe (0), while V163 selects probe under both encodings. Thus the acquired policy is not equivariant under this admissible relabeling. This supplies an exact failure witness, not an assertion that a revised learner will generalize. Unique identifiers may be used for identity/equality or explicit dispatch/tie-breaking, but their arbitrary numeric magnitude carries no necessary task information. Any policy whose *strict* preference depends only on semantic fields and respects nominal identity renaming has unchanged strict preferences under a bijection; ties should remain ties rather than leak nominal order. This follows immediately because the semantic key is unchanged per action under such a bijection. Do not infer that general equivariance guarantees useful policies.

The main implication draws directly on Daniel's earlier information-level idea: apply symmetry/information restrictions to *reasoning operations themselves*. A typed primitive grammar should distinguish nominal identity from genuine numeric evidence, derive/restrict candidate operations based on valid transformations, and check equivariance of discovered preferences. This is a concrete obligation named by a certified failure of the current representation. Preserve all negative results rather than posthoc excluding the ID feature and rerunning V164.

## Validation and replay

Frozen primary experiment exit zero, no mid-run changes. Post-run `tests/v164_replay.py --prefix-replay` independently checked 30 certificate results (29 root intervals + one source bound; other source arm deferred), 452 recorded decision records, all 18 preference pairs, seven ties, and 6400 candidates; separately reproduced all 17 baseline/fork runs including exact recorded state fingerprints, choices, certificate content and paid proxies. Replay itself consumed another 2,870,728 root proxy + 952,224 independent replay proxy (not new evidence); audit wall 15.541s. Five new unit tests passed, plus previously available 123 regressions for 128 total selected passes; two historical fixture/import-dependent tests excluded and named in regression log. Full suite/old archive `tools/verify.py` unavailable without complete clone in restricted workspace. No assertion that entire inherited regression suite passed. Before merge run full clone verification and inherited tests. The prior source snapshots remained exact; freeze source preserved. The assistant supplied the experimental mechanism, preference objective, grammar/domain/caps, encodings and training/transfer selection, intervention sampling and fingerprint adapter. Actual measured action effects, pair ordering, candidate evaluations, fitted key, checked mathematical witnesses and proofs are computed by the engine. The relabel diagnostic was authored by the assistant post-run; no claim engine independently discovered the semantic defect.

From `versions/V164`:
```
tar -xzf runs/v164_development.tar.gz # restore raw frozen run
PYTHONPATH=.:tests python tests/v164_replay.py --prefix-replay
PYTHONPATH=.:tests python -m unittest -v test_outcome_learning
```
Raw report, measured outcomes, acquisition and certificates retained in the archive (SHA-256 manifest inside). `PYTHONPATH=.:tests python tests/v164_experiment.py` repeats the exposed experiment and writes new files; do not overwrite preserved evidence. The prior V163 frozen name is inherited. Full historical regression restore uses inherited fixture bundle at version root.

## Next (V165)

Use typed nominal action objects and explicit admissible relabelings to remove invalid information from the learned policy language. Demand renaming equivariance of strict learned preferences, then use actual outcome indicators/operation definitions rather than numeric codes. Test on controlled relabelings of identical decisions, negative controls where semantic features are insufficient, and prospective distinct problems. Do not add target-specific features; distinguish genuine contextual evidence from insufficient grammar by failure witnesses. Separately assess actual checked outcome improvement *after* charging experiment acquisition. Later consider measured delays, posterior uncertainty and automatic experiment purchase; do not claim learned universal value or G2.

## NOT IMPLEMENTED

- No autonomous discovery of sampling/continuation/loss objective, proof rules, scalar grammar, IDs, thresholds or cost/verification model; no general mathematical strategy discovery.
- No nominally typed/equivariant grammar yet; proof of specific relabeling failure only. No learned representation or endogenous diagnosis of that failure. No guarantee of general preference fit or useful transfer.
- No actual policy improvement under matched *total* training and decision budgets, universal work/value theorem, calibrated cost/benefit, causal optimality with different suffix policy, uncertainty or adaptive/online experiment purchase; no live fork adoption, portable generator snapshots, or persistence across processes.
- No joint representation acquisition, self-discovered scheduling or general cross-domain integration, proof widening or new mathematical operator. No complete solution for unresolved cap/random/hyper arms; source V164 deferred.
- No independently blind mathematics, Qwen runs, G2 amplification, or full inherited regression/archived manifest replay (partial environment); full-clone check required before merge.
