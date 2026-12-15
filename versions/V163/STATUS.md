# Psolver V163 — reconstructing a reasoning procedure from obligations

15 December 2026. Opt-in development continuation of V162. Advances G1 and the charter's self-application/declared-core requirements, not G2. Daniel's necessary-information, elementary-operation, certified-failure, self-application, abstraction and named-object ideas guide this step.

Frozen source/protocol Git commit: `9d6e09dc49c2d83b9409840030a1b2e1e3f540b5`. The final result commit adds the report, audit and raw data; the frozen solver and protocol files remain byte-identical (hashes in `runs/v163_development/freeze_sha256.txt`). V162 preserved unchanged.

## Question, mechanism and theorem

V162 already solves its cost-choice queries using ordinary T. Thus representing the same query again would not be progress. The new `psolve/preference_learning.py` treats **the previously supplied choice expression itself as the unknown object**. Each observed winner/alternative pair is a strict preference obligation, without exposing the V162 score expression to the learner. A supplied generic finite grammar of field access, sign and binary arithmetic is evaluated by actual T term tasks; an independent literal evaluator checks which obligations a candidate resolves or reverses. A second ordinary T minimum selects a component that resolves the most outstanding pairs without reversing any, with supplied syntax and index tie-breaks. The constructed lexicographic sequence becomes a content-addressed typed definition. Actual root, local and source decisions can call this new definition instead of V162's score expression; no teacher fallback during dispatch. Mathematical proof and witness checking remain untouched.

**Elementary soundness proposition (proved):** for finite winner/loser pairs, let the empty lexicographic prefix leave all pairs unresolved. If each appended key is nondecreasing from winner to loser on unresolved pairs, and strictly increasing on at least one, then a previously resolved comparison remains strict and every remaining comparison is equal on the full prefix. Induction on prefix length proves it; previously strict earlier keys dominate later ones. If no pairs remain, every observed winner is the unique minimum in its observed menu. This certifies a finite fit, not minimality, completeness under the grammar/cap, global equivalence to the teacher, or policy utility. Contradictory comparisons return unresolved; no inferred preference receives mathematical proof authority.

## Results — exposed development only

Teacher: actual V162 policy on the three frozen exposed cases grid6, interval29 and random160. Both root arms use the original literal projection checker, not the previous representation synthesis pipeline. Fixed matched 192000 inherited proxy, 3000 maximum branch nodes, local cap 1000, quantum 256. No target answers supplied.

Training observations: 47 choice calls, 44 distinct winner/alternative constraints (many decisions have a single offer). 80 candidate expressions, 3520 pair-expression evaluations plus independent literal rechecks, 82 actual term transitions, 0.299 s acquisition. First selected key `-gain/cost` (exact rational) resolves 43 obligations; second key `id` resolves the last one. Name `preference_` plus canonical definition digest; all four row fields remain in the input schema. No formula, desired answer or chosen key supplied to the learner. The named rule is strictly simpler than the teacher's full integer-scaled ranking in the observed scope; it is **not universally equal**. The name is generated and frozen before transfer. Training runs and acquisition work are not free.

| Problem | V163 verified interval | V162 verified interval | V163 / V162 proxy | V163 / V162 nodes | Selection parity |
|---|---|---|---:|---:|---:|
| grid7 | 14–14 | 14–14 | 148808 / 148808 | 2585 / 2585 | 19/19 |
| cap3 | 9–12 | 9–12 | 125753 / 125753 | 2903 / 2903 | 21/21 |
| coupled35 | 15–15 | 15–15 | 4264 / 4264 | 31 / 31 | 0/0 |
| random161 | 17–23 | 17–23 | 191968 / 191968 | 2885 / 2885 | 13/13 |
| random162 | 16–18 | 16–18 | 191985 / 191985 | 2859 / 2859 | 14/14 |
| source cap2 | upper 6 only | upper 6 only | 178 / 178 | 0 / 0 | 2/2 |

69/69 decisions matched the previous policy on encountered transfer offers. Coupled35 solved in the initial direct pilot; it provides **no evidence of reconstructed-policy decisions**. Source probe transfer covers only two selections; no full theorem about cross-domain strategies. Cap3 and both random controls unresolved under the matched caps. No improvement in bounds, proxy or branch count. Measured arm times in `summary.json` are comparable but single runs and short; no speed advantage claimed. Training + separate acquisition and checking are additional cost; the inherited proxy omits many host and meta costs. Actual root/source decisions use the named T expression, independently checked, not a simulated engine.

### Negative result

The supplied rounding diagnostic distinguishes learned and teacher preferences. With rows `(-1,1,1000000000,1)` and `(0,1,999999999,2)`, V162 chooses -1 (scaled integer gain/cost ties, projected upper breaks the tie), V163 chooses 0 (exact rational). Missing upper/cost tie components were not required by the actual observations. Thus we have reconstructed a **finite compatible policy**, not recovered the exact teacher for all legal offers. The two unstructured cases also remain unresolved; no generality or performance breakthrough. Contradictory synthetic labels failed to produce a name in unit tests.

## Validation, reproducibility and provenance

No held-out mathematics or Qwen arms. The assistant supplied the mechanism, grammar, schema, exposed problem selection, literal encodings inherited from the preceding experiments, scoring-learner objective, protocol and controller integration. The engine evaluated the candidate expressions, selected both components and named the definition, then selected real solver actions. Prior V162 choices are teacher labels, not checked value-of-information outcomes. No changes during the frozen experiment; exit zero.

Independent post-run replay (`tests/v163_replay.py`) checked 15 certificate results (including the two source-bound certificates), 185 recorded choices, 44 training obligations and 80 candidates. All six new tests passed. Selected regression attempt ran 125 tests, 123 passed and two errored on missing historical fixture/import in the partial workspace. A separately logged run of the available subset passed all 123 (6 new + 117 inherited). **The entire inherited 473-test suite was not rerun.** Full local Git clone was blocked by TLS/network restriction. 200 retrieved V162 source/test/encoding/document blobs were checked against GitHub Git object hashes before development. Full old `tools/verify.py` archive check needs a complete clone and was not possible here; old Git tree entries have been preserved rather than reconstructed or edited. The complete inherited V162 checkpoint and compressed fixture bundle remain in the Git tree. No historical test records were manufactured or modified.

From `versions/V163`:
```
tar -xzf runs/v163_development.tar.gz # restore entire original V163 raw run; optional if already unpacked
PYTHONPATH=.:tests python tests/v163_replay.py
PYTHONPATH=.:tests python -m unittest -v test_preference_learning
PYTHONPATH=.:tests python tests/v163_experiment.py # repeat exposed development experiment; writes new results
```
The frozen raw run is preserved in the archive, with SHA-256 manifest `runs/v163_development/MANIFEST.sha256`; avoid overwriting the archived evidence. A complete clone may restore the inherited fixture bundle using the unchanged `python fixtures/restore_regression_data.py`; then run all regressions and `python tools/verify.py` at repository root before merge. Source import and Git freeze are separate from the historical V162 tests.

## Next

V164 should stop using teacher choices as the objective: use checked **measured** outcomes and total paid work of alternative evidence actions to construct an information-value model. Compare exact-state counterfactual experiments using existing V135–V138 mechanisms before purchasing them; avoid uncharged rollouts, and validate prospective choice utility separately from mathematical correctness. A teacher preference witness is not a causal witness of value. Distinguish unknown gain from zero observed gain and the delayed value of enabling a later proof. Only then test fresh, separately selected domains and eventually G2.

## NOT IMPLEMENTED

- No universal decision policy, theorem of optimal value-of-information, or guaranteed recovery of arbitrary procedures; no original mathematical discovery claimed.
- No learned offer generator, resource priors, scoring target, grammar, cost ledger, tie-breaks or feature search beyond supplied bounded schema. No measurement-driven policy construction or paired counterfactual credit assignment yet.
- No synthesis of arbitrary nested strategies; learner greedily composes a bounded sequence of scalar keys. No broad recovery of removed primitive operations, persistent cross-process task state, or automatic retirement of obsolete policy names.
- No joint scheduling of representation acquisition, proof construction, meta-learning and evidence objectives; host orchestration/stages retained. No general cross-domain task scheduler, proof DAG migration, or full cost-accounting equivalence to elapsed time.
- No cold representation synthesis test in V163, no independently blind or novel mathematics set, and no Qwen or G2 amplification. No exact solution claimed for cap3/random controls or complete optimum for source cap2.
- No general efficiency advantage over V162; costs of acquiring a policy are additional and proxies incomplete. No full original archive integrity check or 473-test replay in partial local workspace; full clone validation required before merging.
