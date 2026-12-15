# V172 — checked conditional decomposition and scale

**Positive conditional solver result with genuine negative transfers.** V172 exactly closes 39/60 versus V171 8/60 matched runs on connected synthetic conflict problems. Conditional routes close 38 (one additional exact result from fallback). Nine gaps regress; all are unresolved/fallback routes. No universal improvement or automatic promotion.

Parent V171 archive checkpoint 0fa124d71f9793b2f0897a7b921f63032828741a; V171 full raw archive was uploaded as lossless xz, same decompressed tar bytes. Actual V172 prospective source freeze ba1ca45c63eeecf6a9780ce7ba99e813fd9aa531; 262 local source/input hashes match frozen Git blobs. No post-freeze measured code/case change. Final STATUS replaces prospective placeholder. V172 raw archive contains original source manifest and freeze check.

## Mathematics and evidence

For a separator S, partition remaining vertices into blocks so every original conflict minus S is within one block or empty. For every A subset S, exclude an assignment only by an actual conflict contained in A. Otherwise remove conflicts having any omitted separator vertex, strip selected separator vertices, obtain explicitly checked local residual relations. Thus conditional optimum is |A|+sum local exact optima; global optimum is maximum over *every* separator assignment. Independent checker enforces coverage, no crossing, all assignment masks, explicit canonical-to-original permutations and exact transported induced relation, unchanged local table verification, exact conditional sums, feasible global witness meeting maximum. New opt-in certificate schema, inherited checker unchanged. Exact positional reuse only after verified transport; bounded color-refinement permutation search may return positional form. No trusted canonicalization or separator oracle. Supplied theorem/control and costs disclosed in HARDCODED.md.

Discovery: bounded primal adjacency degree-greedy then immediate split-quality search, width <=3, local size <=12, no inputs about planted structure. Plan complete table route before admission. All new discovery cost (including failed prefixes), projection, canonical operations and structural check are charged in existing work proxy; exact table build/replay and winner recovery also charged. Proxy is selected operation count, not full CPU accounting; inherited metadata remains separately reported, CPU measured end-to-end. Failure is unresolved, not proof of no separator. Existing V171 fallback with reduced remaining work.

## Frozen experiment

60 matched cells across 48,84,120 vertices, 64k/192k/576k budgets, 5 connected families. 2 seeds at 192k, 1 reused at remaining budgets; 30 distinct graphs. 120 main V171/V172, 60 V163/V166 controls at 192k, 15 first-seed V171-component-only ablations, 12 V172-positional ablations = 207 runs. Both root max_local=128 (was 96; established engine bound 128) and table_entries=131072 (was 32768) increased identically across arms. Other inherited worker caps fixed, no training/refit. 207 mathematical certificates, 30 exact independently rerun main trajectories, 179 scoped regression tests (two inherited exclusions in runner).

| Family | Exact V171 | Exact V172 | Sum gap V171 | Sum gap V172 | Paid V171 | Paid V172 | CPU s V171 | CPU s V172 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| width1 repeated |2/12|12/12|69|0|2636911|440300|10.882|0.651|
| width2 repeated |2/12|11/12|52|10|2537700|661743|9.132|0.945|
| width3 permuted |1/12|8/12|99|51|2876932|1505213|10.266|1.987|
| width2 heterogeneous |2/12|7/12|69|44|2570919|1636505|9.878|2.957|
| random connected |1/12|1/12|120|125|2882670|2894785|17.072|14.424|
| total |8/60|39/60|409|230|13505132|7138546|57.229|20.963|

Paired gap 31 strictly better, 20 ties, 9 worse; paid 46 lower, 1 equal, 13 higher; measured CPU 58 lower, 2 higher (one observation per run, not equal CPU budget). Sum charged work -47.14%, gap -43.77%, sum normalized gaps 4.24583 to 2.35595; wall 57.342 to 21.032s (-63.32%), CPU 57.229 to 20.963s (-63.37%). Independent external replay proxy 4,104,864 vs 2,299,350; V172 includes structural replay charge. Internal V172 new planning 1,156,017 + structural 351,510, 535 proven name reuses, 1,153,024 table entries built vs 16,384, search expansions 25,998 vs 129,293. All operations not equal cost; CPU observation is useful corroboration, not complexity theorem. Conditional route 38 closed, 8 table/total-budget failures, 11 width/search unresolved, 3 planning-cap cutoffs. Of 9 gap regressions, 4 random width/search failures, 2 width3 table/total, 1 width3 planning cap, 2 heterogeneous table/total. No admitted exact route regressed.

| Size | Exact V171 | Exact V172 | Gap V171 | Gap V172 | Paid V171 | Paid V172 |
|---:|---:|---:|---:|---:|---:|---:|
|48|8/20|15/20|27|16|3266728|1884567|
|84|0/20|14/20|140|67|5119073|2474514|
|120|0/20|10/20|242|147|5119331|2779465|

| Budget | Exact V171 | Exact V172 | Gap V171 | Gap V172 | Paid V171 | Paid V172 |
|---:|---:|---:|---:|---:|---:|---:|
|64000|0/15|5/15|125|102|959008|848630|
|192000|3/30|21/30|204|103|5497235|3467154|
|576000|5/15|13/15|80|25|7048889|2822762|

### Relabeling ablation, first seed at 192k

| Size, width3 permuted | Raw distinct positional | Checked canonical identities | Positional planned entries | Canonical entries | Positional interval / paid | Canonical interval / paid |
|---:|---:|---:|---:|---:|---|---|
|48|28|14|71680|43008|[21,21] /153645|[21,21] /112781|
|84|49|14|157696|43008|[34,41] /191950|[36,36] /141712|
|120|70|14|243712|43008|[48,61] /191997|[52,52] /176787|

This isolates genuine exact relabeling reuse for first-seed permuted patterns; canonicalization overhead is not universally worth it. Across all 12 matched positional ablations, canonical gaps 2 better, 9 tied, 1 worse; paid 3 lower, 8 higher, 1 tie. On repeated order-preserving and heterogeneous cases canonicalization often buys no reuse, is more costly. Second width3 seed at 120 and 192k conditional acquisition unaffordable (gap 19 vs V171 17); not universally successful.

120 first-seed width1: V172 [51,51] at 41,492 across all budgets; V171 [48,57] after 575,976 at high cap. Width2 repeated: V172 [51,51] at 65,347 (192/576k); V171 [50,59] after 575,993. Width3 permuted: [52,52] at 176,787 vs [48,60] after 576k. Heterogeneous [50,50] at 265,919 vs [49,57] after 575,964. Random [40,55] identical at high cap; discovery charged. Heterogeneous local names not repeated; exact separability alone can help. Width-three enumeration cost grows with assignments, distinct patterns and scans, so not constant in general.

### Previous neutral results

At 192k (10 runs per size), aggregate gaps:
| Size | V163 | V166 | V171 | V172 |
|---:|---:|---:|---:|---:|
|48|14|13|13|4|
|84|76|68|68|22|
|120|122|123|123|77|

V166 vs V163 8 better, 16 ties, 6 worse; CPU lower in 23/30. Earlier possible scale crossover in V171 does not straightforwardly extend to 120 here. V171 and V166 intervals/paid identical across all 30 middle-cap trials; V171-component-only and full V171 identical across 15 first-seed middle-cap intervals/paid. No separate live benefit from the general V171 cover menu measured on these tasks.

## Gate and next step

Keep opt-in conditional exact route as positive evidence, do not promote as general controller. New bottleneck: conditional proof all-or-nothing route; costly discovery and unnecessary canonicalization can consume budget and harm fallback. Next V173: costed incremental acquisition of conditional upper/lower obligations, use cheap explicitly checked per-assignment bounds and feasible witnesses, retire assignments proven dominated by global incumbent, only buy missing information whose reduction is needed for closure, share residual proofs with exact transports; preserve conservative certified upper even when unable to close. Cheap bounded structural admission tests vs current full discovery, component-permutation gate and matched extra-budget/CPU controls; include width>3/no-separator controls and multiple new seeds. Verify any new upper proof independently. No blind external benchmark/G2 Qwen, source projection, full original archive verifier, merge or tag.

Independent saved-certificate audit including positional ablation: 47 conditional certificates, 194 enumerated assignment branches, 1,056 checked transported occurrences and 446 unique checked tables across conditional runs. All 207 certificates and 30 selected reruns reproduced; 11 total-table-budget, 11 width/search and 3 planning-cap failures across V172 and positional ablation retained.
