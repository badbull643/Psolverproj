# Psolver V166 — empirical scope of typed reasoning preferences

15 December 2026. Opt-in continuation of V165. G1/Charter 2c/2d, no G2. Initial frozen commit `ef649af8128d77fb6763266651ef8904d3f59e72` stopped at source-case binding before any task execution (double portable encoding produced an unsupported list). Log, original freeze SHA and manifest retained. Corrected serialization only, verified that the first binding is well-defined, then refroze at `e5e32f8d9ab732a706681145ab3b0575e0fc5fee` before any outcome or preference was observed. No protocol/learner changes or mid-run intervention in the successful frozen run. 97 inherited source blobs + seven prior scripts/inputs matched V165 exact GitHub object IDs before initial freeze; final frozen SHA-256 manifest rechecked.

## Question and mechanism

V165 prohibited nominal-ID arithmetic but learned ascending predicted gain/cost on root-only continuations and applied this to source decisions, preferring zero-gain defer. V166 treats the operation itself as an object with local identity, nominal operation role, predicted quantities and task context. The existing dispatcher defines roles (not autonomously discovered): root upper-search, lower-search, cover; local direct continuation or cover; source defer or probe-restriction. This is a semantic adapter for existing sentinel IDs and candidate dispatch, NOT arithmetic on those IDs. Roles are nominal equality information. Use the already-typed V165 scalar grammar and finite lexicographic optimization, but independently learn one numeric key per context. The new content-addressed policy also binds distinct measured strict-comparison checkpoint signatures for each unordered operation-role pair. A strict comparison is eligible only if that pair occurs at two or more distinct measured checkpoints in its own context. Duplicate observations at one checkpoint cannot inflate coverage. This count is an **empirical coverage threshold**, not a confidence estimate, a significance test, or a proof of predictive sufficiency. In particular, two source training menus have identical numeric values but distinct problems/signatures.

On a real menu, compute the entire non-dominated set in actual ordinary T, with a strict edge only if (i) the pair's comparison is eligible and (ii) one action's fitted context-local scalar key is smaller. A single scalar lexicographic order prevents cycles even with missing edges; at least one nondominated offer exists. An independent literal evaluator checks the set and lists unsupported comparisons. If multiple survivors remain, use the explicit fixed V163 prior restricted to them. Log fallback separately. With no supported comparisons there is no learned ordering, and fallback may decide the entire menu. This is not a claim of autonomous abstention from solver execution. The unguarded control enables ALL role pairs of the same learned context key, with otherwise identical rules. This isolates the added coverage gate from context-specific learning. V163/V165 are additional comparators.

**Invariant relation proposition:** a bijection of dispatch identities that carries the nominal role and quantitative features of each action with it preserves the applicability predicate (context/role pairs only), numeric key (V165 induction), strict edge relation and resulting nondominated set. This claim applies to typed offers, not a raw recoding interpreted by the old dispatcher as a different operation, nor the V163 singleton fallback, nor the full solver. Incomparable choices/ties remain unresolved by the learned relation. The contract does not establish that role alone is sufficient to determine utility, or that an edge is correct in an unmeasured problem state.

## Measurement and acquisition

Root: reuse exact 18 strict preferences from V164, excluding 7 equal-outcome pairs. Six originally captured root checkpoints, five contributed strict labels. Prior acquisition 17 runs incl. 14 interventions, 2,870,728 paid proxy, 952,224 external replay proxy; 49,854 duplicated prefix units. Prior solve 8.567s, verify 2.167s, fingerprint 2,442,535 bytes/.029s; separately reported V164 full acquisition replay cost not new labels.

New standalone source cap2, source grid3, local random160, local random161 and local hyper164. On each, fixed V163 prefix/suffix, first up to two nontrivial menus of the indicated scope, force up to three actually offered alternatives in deterministic ID order using a T task. Five such checkpoints, each first relevant opportunity; no additional qualifying second opportunity on baseline. For source/local, objective smaller independently checked final upper (trivial ground cardinality bound n when deferred; no acquired certificate), then higher preference for smaller continuation paid proxy. Root uses previously checked width. Zero lower in source/local logs is a bookkeeping reference for upper-only objective, NOT a measured lower-search result. Same evidence verifier and literal original witness where applicable. All labels conditional on fixed suffix/horizon, objective and state; no assumption of globally optimal action.

| New acquisition task | Baseline upper (paid) | Forced alternative checked upper (paid) |
|---|---|---|
| source cap2 | 6 (178) | deferred, cardinality 9 (0) |
| source grid3 | 6 (178) | deferred, cardinality 9 (0) |
| local random160 | 25 (64000) | 24 (98944); 24 (119680) |
| local random161 | 25 (64000) | 25 (85696); 23 (111232) |
| local hyper164 | 20 (64000) | 20 (128032); 20 (128032) |

13 new full runs including 8 interventions; all fingerprints matched. 10 strict new pairs (2 source, 8 local), one exact tied outcome excluded. Total 28 strict observations. New acquisition paid 863,972 proxy incl. 24,576 duplicated-prefix units; external proof replay 350,962; solve 3.595s and verify 1.326s, fingerprint 2,032,354 bytes/.019s. Historical + new training paid 3,734,700, external replay 1,303,186, not including separately reported audit replay or meta work. No matched total cost claim.

For each context, 48 admitted components and 2304 one/two distinct component candidates, measured finite objective gap/upper loss, work loss conditional on equal bound objective, failed strict comparisons (including ties), tie count, syntax size and indices. Three independent T optimizations with literal exhaustive cross-check: 144 elementary component evaluations, 1344 component-pair evaluations, 6912 composed candidates, 64,512 policy-pair evaluations, 147 T transitions, .847s learning. Named scope policy `scoped_preference_5f43028ed25ef6fdf18d04e589f1b0d149295ebc7f1328af5ad0c470fa3d4a2b`. Keys all ascending:

| Context | Learned key(s) | Strict pairs | Distinct strict checkpoints | Empirical (bound loss, work loss, failed strict comparisons, ties) |
|---|---|---:|---:|---|
| Root | predicted gain / predicted cost | 18 | 5 | (0,2548,7,0) |
| Local conflict | predicted gain, then projected upper | 8 | 3 | (0,20736,1,0) |
| Source probe | projected upper | 2 | 2 | (0,0,0,0) |

Source probe vs defer eligible; **probe vs probe not eligible** because both acquired source comparisons are one probe against defer. Root cover-cover, cover-lower, cover-upper, lower-upper each eligible; local cover-cover and cover-direct eligible. No guarantee on unseen menu pairs. No role-specific preferred action, teacher output, expected optimum or extra target-specific mathematical rule supplied. The source's training menus are both size 9, identical numeric offer patterns and equal measured outcomes; two distinct signatures do not make them diverse evidence. No strict-profile contradictions appeared in context-local training (V165 diagnostic), and fit is not exact in two contexts.

## Transfer

Same root solver cap 192000 paid proxy and 3000 search nodes, local task limit 1000, quantum 256, candidate cap 4; same logical problem definitions and proof verifier in four rerun arms. V166 frozen name before transfer. Existing cases exposed or exposed-family workloads; newly generated deterministic mixed166 (46 vertices, seed166, pair/triple probabilities .075/.018) used only transfer root and local, correlated between two task modes. Source cap2 and grid3 now training, NOT held out. Source grid4/cap3 are new source task sizes/contexts relative to these labels but use exposed problem families. Source/local rows report verified upper only (defer shown instead of trivial n). Root intervals not presumed optimum unless equal. V166_unguarded identical to V166 in all mathematical results, paid proxy and dispatch sequences, so omit redundant column here (raw summary includes it).

| Case | V163 checked | V165 checked | V166 checked | V163 paid | V165 paid | V166 paid |
|---|---|---|---|---:|---:|---:|
| grid7 | 14–14 | 14–14 | 14–14 | 148808 | 188180 | 188180 |
| cap3 root | 9–12 | 9–14 | 9–14 | 125753 | 191994 | 191994 |
| coupled35 | 15–15 | 15–15 | 15–15 | 4264 | 4264 | 4264 |
| random161 | 17–23 | 17–23 | 17–23 | 191968 | 149136 | 149136 |
| random162 | 16–18 | 16–18 | 16–18 | 191985 | 191983 | 191983 |
| hyper164 | 13–20 | 14–20 | 14–20 | 191950 | 191952 | 191952 |
| mixed165 | 15–19 | 17–20 | 17–20 | 191971 | 191952 | 191952 |
| mixed166 | 14–20 | 16–23 | 16–23 | 191978 | 187169 | 187169 |
| source grid4 | upper 8 | deferred | upper 8 | 544 | 0 | 544 |
| source cap3 | upper 12 | deferred | upper 12 | 5398 | 0 | 5398 |
| local random162 | upper 19 | upper 19 | upper 19 | 64000 | 64000 | 64000 |
| local mixed165 | upper 20 | upper 20 | upper 20 | 64000 | 134144 | 134144 |
| local mixed166 | upper 21 | upper 21 | upper 21 | 64000 | 128128 | 128128 |

**Positive source result:** Scoped measured preference selects a probe rather than defer under two unseen source sizes. Independently checked bounds 8 and 12, paid 544 and 5398, both exactly V163's performance. This repairs V165's no-certificate source behavior in those cases; it is not superiority to V163, or new mathematical theorem learning. The local key differs from V165 but in these three standalone local comparison cases the resulting upper/paid values match V165. Local mixed165/166 >2x or approximately 2x V163 cost for same upper; root cap3 regresses, fresh mixed166 narrower interval with V163 (6 vs 7), despite V166 stronger lower and less paid; root grid7 costs more than V163. Coupled35 no choices, no evidence of learning. No general solver improvement.

**Gate ablation is negative for performance:** 125 decisions V166 incl. 5 explicit V163 fallback calls; only two unsupported pair occurrences at two menus (source grid4 and cap3), no other unsupported pairs on these transfer paths. In the cold grid4 menu, defer (gain0,cost1,upper16), two probes (each gain1,cost512,upper15); cap3 similarly defer upper27 and two probes gain1,cost4374,upper26. Guarded learner eliminates defer based on supported probe-vs-defer relation, preserves both probes and identifies the unmeasured probe/probe comparison. Unguarded learner also preserves both probes because features are identical. Both fallback pick same probe and prove the same bound. No actual guard-induced dispatch change in 13 cases: all guard/unguarded dispatch sequences, cert content, and paid units identical. Therefore source improvement reflects context learning/new measurements, not gate benefit. The explicit unsupported-comparison result is still useful and distinguishes absence of evidence from observed ties.

Totals over 13 heterogeneous tasks (not a unified objective): V163/V165/V166/V166_unguarded paid proxy 1,436,619 / 1,622,902 / 1,628,844 / 1,628,844; search nodes 22,883 / 19,699 / 19,699 / 19,699. Decision occurrences 112 / 123 / 125 / 125; distinct term tasks 66 / 108 / 115 / 115. External replay proxy 528,251 / 522,482 / 525,453 / 525,453. Solve wall seconds 5.047 / 3.971 / 4.088 / 4.072, external verify 1.564 / 1.228 / 1.212 / 1.205. Term work, population CPU and input projection separate in raw logs; proxy excludes meta CPU and is not calibrated wall time. Do not compare totals as if different final cert quality were interchangeable. Acquisition costs dominate small transfer savings; no matched total budget, statistical or broad generalization claim.

## Validation

Preregistered diagnostics: all pair transpositions and disjoint recoding on five new and six reused checkpoint menus plus supplied control — 69 transformations, 0 relabel failures for semantic survivor sets or unsupported pairs; 78 T transitions incl. baseline menus and dedup. Per-context role equality preserved through recoding. No singleton fallback equivariance claimed.

Successful frozen primary run exit zero; SHA256 source/input checks pass. Post-run `tests/v166_replay.py --prefix-replay`: rederived all 28 strict labels (including exact reused input), 1 new outcome tie, evaluated 144 symbolic component signs and 6912 compositions independently, reconstructed support sets, verified 61 mathematical certificates (11 new measurement + 50 transfer) and 4 deferred cardinality cases, 518 actual decisions (33 new measurement + 485 transfer), 69 relabel transformations. Replayed all 13 new training runs including fingerprints, decisions, certificate content and paid work. Additional audit cost: independent proof replay proxy 2,452,601, plus re-executed acquisition paid 863,972 and its external replay proxy 350,962; 14.138s audit wall. All 141 selected tests (6 new +135 inherited available) passed. Two fixture/import-dependent tests explicitly excluded; full inherited suite and historical archive verifier remain unrun in partial workspace. New version saved separately; full repository verification required before merge.

Provenance: Daniel's ideas motivate distinction of necessary information, typed names and self-application. Assistant supplied role/context adapter, scopes, threshold, cost objective, fixed sampling/tasks, fallback prior, typed grammar, control and replay; engine computed measured outcomes, strict preferences, support sets, finite typed keys, scoped minimizer sets, mathematical evidence and checked transfer. No automatic representation search or learned scope conditions beyond counts for supplied categories.

## Replay and artifacts

The complete raw `runs/v166_development.tar.gz` (328 KiB) is retained in the experimental workspace, with SHA-256 manifest inside. Its direct GitHub upload was rejected by the security reviewer; explicit user approval is pending. This checkpoint includes source, protocol, aggregate status, replay code and the small named result definition, NOT the full raw run (or raw measurements/logs). The initial pre-task failure log is in the frozen lineage. Full audit of the preserved raw archive requires obtaining that archive. With the raw archive placed in `versions/V166/runs/`:

```
tar -xzf runs/v166_development.tar.gz
cd runs/v166_development && sha256sum -c MANIFEST.sha256 && cd ../..
sha256sum -c runs/v166_development/freeze_sha256.txt
PYTHONPATH=.:tests python tests/v166_replay.py --prefix-replay
PYTHONPATH=.:tests python -m unittest -v test_scoped_preferences
```

Full primary rerun: fresh copy, `PYTHONPATH=.:tests python tests/v166_experiment.py`. Historical fixture restore required for full suite. Raw output archive SHA-256: `f760a97c7498356663ee54628b062a328ea9cccdcee08dab8df8f9d355405277`. Do not treat this hash as evidence of remote archive publication.

## Next (V167) — discovering state-dependent applicability and value of missing information

This result shows the predefined operation context can be necessary, but does not show why a strategy works *within* a context. Root and local regressions persist, and gate only detected an identical-feature source choice. The concrete next question is: **which further information can distinguish two situations that share the same operation roles but require different decisions, and is that information worth acquiring?** Do not merely add more hardcoded context names. Use same-scope counterfactual contrast pairs with outcomes measured under a fixed horizon, including controlled variations of remaining proof gap, already checked evidence, offered proof-operation structure, predictions and budget. Treat state descriptions and applicability predicates as typed named candidate objects; discover minimal separating predicates over generic elementary operations; certify identical descriptors/conflicting requirements or insufficient coverage with an explicit witness and measure the cost of acquiring further evidence. Keep data acquisition, learner and proof costs distinct; compare against same-data unconditional context learner, prior and budget-matched acquisition/solve control. Preserve any inability to discover useful distinctions. This moves towards the project goal of abstracting and reusing reasoning conditions, rather than a collection of hand-labelled strategies.

## NOT IMPLEMENTED

- Autonomous discovery of operation meanings, domain roles, supplied task contexts, loss, thresholds, sampling or fallback. No structural action features beyond role; no state-dependent representation synthesis, proof of causal relevance, confidence estimator, independent/distinct distribution evidence.
- No proof of correct future preferences or complete solver invariance, no reliable gate-induced performance improvement, no autonomous experiment purchase or online adaptation, no matched total-cost improvement.
- No mathematical primitive acquisition, full resolution of cap/random/hyper/mixed root cases, general mathematical problem solving, weak Qwen or blind evaluation.
- Historical archive verification/full inherited test suite remain outstanding; no merge or release tag.
