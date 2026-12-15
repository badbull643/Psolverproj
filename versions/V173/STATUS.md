# V173 — Incremental conditional proof obligations (development)

**Disposition: promising partial-information advance; mixed exact-closure result. Opt-in research branch, not a promotion of the default solver.**

Parent: V172 commit `42a362035534860cdc26cce5963bd805effc7d38`. Prospective protocol and measured implementation frozen at `9b78cc7b720f349262dfe28cd5fcc0785982cd1d` before main runs. 268 source/input Git blob identities and SHA-256 hashes were checked against the freeze. Results/report and archive are post-freeze additions; no measured source or cases changed.

## Hypothesis and mechanism

V172 enumerates all separator assignments but requires a complete exact local-table plan to accept its conditional decomposition. A partially solved decomposition can still carry useful rigorous bounds. For every feasible separator assignment A, after conditioning and splitting disjoint residual blocks, a disjoint pack of conflict edges of size p forces at least p omissions from a k-vertex block; its upper is k-p. A concrete feasible local witness supplies a lower. A checked exact table can replace either bound. Sum block bounds plus |A|; maximize upper over all feasible assignments and verify a global feasible witness for lower. Infeasible assignments carry explicit conflict witnesses. Hence a branch with upper <= checked global lower cannot improve the optimum, and need not receive further exact tables. Equality proves exactness. Independently checked conditional and inherited search intervals on the identical instance intersect soundly.

New `conditional_interval_v1` checker reconstructs every assignment, residual partition, mapping, pack or table, branch upper and global witness. `conditional_intersection_v1` independently checks both certificates before intersecting. Existing checkers/workers unchanged. No fingerprints are trusted as isomorphism proofs. Position-first evidence is built cheaply; optional exact relabeling is gated by necessary invariant buckets and an optimistic savings budget. When planning hits cap, retain positional proof if possible. Acquire uncertain table identities only for active branches, using a deterministic potential-progress/cost score (not guaranteed progress). Recompute actual witness and upper, update every occurrence and retire dominated assignments. A bounded top-six candidate split pass replaces exhaustive split candidate discovery. Reserve a quarter of post-check remaining budget for fallback when complete acquisition is unaffordable; ordinary search can reuse bought exact identities. See V173_PROTOCOL.md and HARDCODED.md.

## Frozen matrix and scope

36 distinct connected synthetic instances, at 48/84/120 vertices; six families (width1 repeat, width2 heterogeneous, width3 permuted, width3 heterogeneous, width4 repeat, random connected). Same width <=3 and block <=12 as V172. Width4 is planted, not certified minimum width. Fresh seeds 17301 and 17302. Caps 64k, 192k, 576k work units; first seed at every horizon; second at 192k. 72 matched V172/V173 cells, 36 V171 middle-cap controls, and 12 cells each for V173-full and V173-always (first-seed middle-cap positive families): 204 total runs. Same proxy caps and existing metadata accounting as V172, including 128 maximum local root and 131072 table entry cap. New planning/failure prefixes, envelope, invariant and mapping, scheduling, structural checking and recovery charged; CPU and wall separately measured, not equal hard CPU limits. Main 600s and independent audit 600s deadlines. No fitting/refitting, no blind/G2 or general complexity claim.

## Matched main results (72 cells)

Gap is sum of certified U-L, not a count of solved instances. CPU/wall are sums in seconds. Work is the inherited proxy, not elapsed time.

| Metric | V172 | V173 |
|---|---:|---:|
| Exact | 34 | 33 |
| Gap | 370 | 322 |
| Sum normalized gap (gap/n) | 3.85298 | 3.31548 |
| Work | 11265877 | 10502981 |
| CPU | 31.109 | 28.470 |
| Wall | 31.132 | 28.482 |
| External replay work proxy | 3071405 | 3552373 |
| Planning work | 1801937 | 1365460 |
| Structural/check work | 297453 | 941461 |
| Scheduler work | 0 | 33691 |
| Exact table entries | 1286656 | 1421824 |
| Search nodes | 57601 | 48984 |

Gap -12.97%, charged work -6.77%, CPU -8.48%; replay proxy +15.69%. Pairwise gap: 22 better, 48 tied, 2 worse; paid work 48 lower, 21 higher, 3 equal; CPU 40 lower, 32 higher. CPU timing is noisy and includes no hard matching constraint.

| Family (12 cells each) | Exact old→new | Gap old→new | Work old→new | CPU old→new |
|---|---:|---:|---:|---:|
| width1 repeat | 12→12 | 0→0 | 425933→319056 | 0.549→0.385 |
| width2 heterogeneous | 7→7 | 42→24 | 1610482→1425642 | 3.042→2.622 |
| width3 permuted | 9→7 | 38→48 | 1523489→1603464 | 2.039→1.810 |
| width3 heterogeneous | 3→4 | 73→42 | 2630062→2115922 | 7.501→3.294 |
| width4 repeat | 3→3 | 80→75 | 2354052→2336991 | 7.532→8.658 |
| random connected | 0→0 | 137→133 | 2721859→2701906 | 10.446→11.702 |

| Vertices (24 cells each) | Exact old→new | Gap old→new | Work old→new |
|---|---:|---:|---:|
| 48 | 16→16 | 29→22 | 2772033→2414927 |
| 84 | 10→11 | 114→100 | 4100074→3671682 |
| 120 | 8→6 | 227→200 | 4393770→4416372 |

| Work horizon (cells) | Exact old→new | Gap old→new | Work old→new |
|---|---:|---:|---:|
| 64k (18) | 3→3 | 157→144 | 1065494→1028715 |
| 192k (36) | 20→18 | 157→133 | 5183213→4924750 |
| 576k (18) | 11→12 | 56→45 | 5017170→4549516 |

At the middle cap V171 exact 5, gap 242, paid 6539968, CPU 19.881; V172 exact 20 gap 157; V173 exact 18 gap 133. V173 vs V171 gap improves 21/36 cells and ties 15. Scale/horizon signal is conditional, not monotonic improvement: 120-vertex aggregate gap better but exact and paid work worse. Width4/random discovery planning spent 578585→88750; actual CPU increased for both controls as fallback could spend more search work.

## Mechanistic evidence

V173 routes: 30 conditional exact, 15 retained partial, 24 bounded-discovery unresolved, 3 planning cap. Three ordinary-fallback exact closures account for total 33 exact. Across 45 conditional results, initial aggregate interval gap 291 decreases to 68. Of 802 initially uncertain task identities, 417 acquired, 385 skipped; the latter include affordable/unaffordable unresolved obligations, not all proven unnecessary. In the 30 *exact* conditional routes alone, 348 initially uncertain identities, 264 bought, 84 skipped (26/30 skipped at least one). No exact table was needed on one 120-vertex width1 graph at each of three budgets: both exact [60,60], work 39250→18640, one uncertain identity dominated. This is one graph, not three independent instances. Each of 15 partial certificates strictly tightens the same-run remaining-budget fallback, none of these fallbacks tightens the conditional interval. That is evidence of retained information, not comparison with separate full-budget search.

Examples:
- 120 width3 heterogeneous seed 0 at 576k: V172 [49,58], V173 [50,51], work 575952→575979; 39 of 56 uncertain tables bought. At 192k, [49,61]→[50,56], 9 of 56 acquired.
- 84 width3 heterogeneous at 192k seed 0: V172 [35,40], V173 [35,38]; 18 tables bought, remaining-budget fallback [35,43], full-purchase ablation [35,41].
- Both regressions are 120-vertex width3 permuted middle-cap: V172 exact [52,52] / [49,49], V173 [52,58] / [49,54]. The position-first/gated relabel schedule can consume much of discovery budget yet leave fragmented identities; on seed 0 it consumes planning cap 80000, then at 576k exact closes at 294193 versus older 182851. V172's efficient canonical route remains valuable.

## Same-cell ablations (12 selected positive-family middle-cap cells)

| Arm | Exact | Gap | Paid | CPU | Planning |
|---|---:|---:|---:|---:|---:|
| V173 full-purchase-or-none | 8 | 37 | 1567972 | 2.113 | see summary |
| V173 always relabel | 7 | 22 | 1501512 | 1.868 | 502225 |
| V173 incremental/gated | 8 | 19 | 1422991 | 1.875 | 355724 |

Incremental vs full: 4 gaps better, 8 tied, none worse; 110 tasks acquired vs 85, since all-or-none refuses acquisitions when the full plan does not fit. Gated vs always: 3 better, 9 tied, none worse on gap; cheaper charged planning, CPU essentially flat. Ablations are restricted small selected slices, not independent full-matrix causal attribution. The cheaper discovery pass and envelopes also differ from V172.

## Verification and reproducibility

204 saved certificates independently replayed, 36 selected middle-cap trajectories rerun, 188 scoped inherited/new unit tests passed (9 dedicated V173 tests). Across all V173 arms the audit checked 45 exact routes, 24 partial routes, 600 acquisitions, 372 assignment branches, 671 skipped uncertain identities, 23 partial-vs-fallback improvements and 2 fallback-vs-conditional improvements. No claim of full historical repository verifier, independent formal proof-assistant validation or blind G2 transfer. Raw archive includes every result record, measurement, certificate, trace, freeze manifest/check log, protocol, experiment and replay logs, regression log and post-analysis scripts/output. See runs/v173_archive_parts/README.md for reconstruction and checksum verification.

## Next: V174 adaptive proof route

Preserve V172's economical canonical exact route; make V173's positional intervals available first, then lazily canonicalize only currently active uncertain patterns where the checked work model warrants it. Reuse verified partial equivalences instead of repeatedly paying failed canonical search. Compare an admitted exact route, incremental proof acquisition, and ordinary search using budgeted observable evidence (no hindsight/oracle). Revisit checker overhead and externally replayed work, measure under both inherited charged proxy and controlled end-to-end CPU limits. Fresh heterogeneous, permuted, mixed and negative cases with larger feasible scales and independent seeds. Acceptance must not mask lost exact closures with aggregate gap. Hand-coded structural theory, eligibility, scoring and limits remain explicit; no broad solver generalization or default promotion.
