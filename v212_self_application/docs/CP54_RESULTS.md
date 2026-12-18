# CP54 — composed source graph cuts, exposed matched results

Frozen source commit: `dbd5cb4a90337b3243c82d01b4f94747b5c1689b`.
Strict source SHA-256: `ae4d40a0f3b05ddeb8afbb1e2b8d36c9d4af76c143da64852bb086c05cda54ef`.
All 77 staged Python files matched Git blob identities at freeze. The three arms shared the same frozen input and source; proof_rules.py, scoped_proof.py and elementary.py match CP53 byte for byte. Exposed developer-selected panel frozen before launch, not an independent unseen panel. No expected answers or inverse-operation table in the cut module.

## Matched result

| Arm | Certified required branches | Full paid | Transitions | Events | Cut uses |
|---|---:|---:|---:|---:|---:|
| A CP53 control | 6/16 | 24,690,122 | 71,208 | 216,027 | 0 |
| B four-port cuts | 6/16 | 24,019,376 | 68,150 | 209,751 | 1 |
| C six-port cuts | 9/16 | 19,397,671 | 50,399 | 160,599 | 4 |

B full ledger reduction vs A: 2.72%. C vs A: 21.44%. C vs B: 19.24%.
Paid is deterministic metered work, not wall seconds. Branch paid includes replay and post-certificate acquisition; full ledger adds outer accounting. B/C add extraction and source admission overhead even on already-solvable claims.

| Branch / claim | Mode | A paid / outcome | B paid / outcome | C paid / outcome |
|---|---|---:|---:|---:|
| 0 train grouped denominator | train | 848,351 / certified | 857,904 / certified | 857,904 / certified |
| 1 train bounded subtract | train | 34,872 / certified | 47,481 / certified | 47,481 / certified |
| 2 new four-port topology | cold | 845,162 / certified | 855,851 / certified | 855,851 / certified |
| 3 new four-port topology | candidate | 892,188 / certified | 135,119 / certified | 135,112 / certified |
| 4 five distinct ports | cold | 1,645,914 / bounded | 1,645,921 / bounded | 1,645,921 / bounded |
| 5 five distinct ports | candidate | 1,680,341 / bounded | 1,680,532 / bounded | 145,412 / certified |
| 6 five ports, repeated constant | cold | 1,638,014 / bounded | 1,638,021 / bounded | 1,638,021 / bounded |
| 7 five ports, repeated constant | candidate | 1,679,768 / bounded | 1,679,966 / bounded | 145,320 / certified |
| 8 six distinct ports | cold | 1,659,122 / bounded | 1,659,129 / bounded | 1,659,129 / bounded |
| 9 six distinct ports | candidate | 1,693,381 / bounded | 1,693,577 / bounded | 156,311 / certified |
| 10 incompatible bounds | cold | 1,648,451 / bounded | 1,648,458 / bounded | 1,648,458 / bounded |
| 11 incompatible bounds | candidate | 1,688,744 / bounded | 1,707,456 / bounded | 1,707,453 / bounded |
| 12 CP53 whole-graph control | cold | 840,381 / certified | 849,933 / certified | 849,933 / certified |
| 13 CP53 whole-graph control | candidate | 117,362 / certified | 144,701 / certified | 144,701 / certified |
| 14 repeated unknown nonlinear | cold | 3,986,868 / bounded | 3,986,873 / bounded | 3,986,873 / bounded |
| 15 repeated unknown nonlinear | candidate | 3,692,453 / bounded | 3,692,602 / bounded | 3,692,617 / bounded |

## Actual source-derived cuts and consumers

Training claim 0: `exists(x, integers(), 31*((x+9)*13)==25792)`. Actual consumed recipe `((25792/(31*13))-9)` yields a two-context multiplication cut (nested grouped denominator) and a one-context add cut. Training claim 1: `exists(x, integers(0,100), x-17==35)` yields an observed one-context subtraction cut, with an actual two-branch membership proof. Two training origins and zero linear fragment bundles are carried forward. These are checked graph objects built from original source recipe and proof nodes. No copied source numerical conclusion is admitted.

| Target branch | Constructed witness | Ports | Cut links | Distinct origins | Proof nodes |
|---|---|---:|---:|---:|---:|
| 3 | `((1038+7)/(19*11))` | 4 | 2 | 2 | 16 |
| 5 | `(((4812-5)/(19*11))+7)` | 5 | 3 | 2 | 19 |
| 7 | `(((6652-5)/(17*17))+7)` | 5 | 3 | 2 | 19 |
| 9 | `((((4808+4)-5)/(19*11))+7)` | 6 | 4 | 2 | 22 |

The four targets have different body head topologies from both training claims. The repeated literal target uses two distinct projected positions with literal 17; this is not a repeated unknown. The six-port target connects four cuts, including reused one-context structure. Membership lower/upper obligations are checked under the actual target domain. The deliberately incompatible bound case refuses competing graph plans and no arm claims nonexistence; the repeated unknown nonlinear case remains bounded. The pure whole-graph control continues to certify via CP53.

## Verification

All 21 certified original claims from the three isolated sessions replayed in fresh processes. All 45 selected regression and engineering controls passed. Source catalogue lineage, cut acquisition, target plan regeneration, every local graph request/return/refusal and its measured paid cost, exact consumer result and original root proof were checked by the separate post-run event audit. The first audit reporting invocation shadowed its output-directory variable after cut use; corrected and rerun on the exact same frozen outputs. No candidate source or run changed.

| Arm | Cut offers | Plans | Slices | Refusals | Uses | Measured interpreter paid | Compilation paid |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| B | 2 | 4 | 96 | 2 | 1 | 7,862 | 73,731 |
| C | 5 | 10 | 345 | 2 | 4 | 32,259 | 154,013 |

In the wide arm four actual shared-node returns, 88 checked requests, 76 checked returns, four root consumers and two failed alignments were reproduced. The four-port arm recorded one shared node return and two failed alignments. Across B/C all 441 cut slices and all five consumer receipts reproduced.

The audit validates new cut-origin promotion after consumption; evaluation branches are intentionally nonpublishing. The promotion/re-admission and active resume are also exercised in actual engineering episodes. Full raw evidence retained separately; public summaries and raw hashes committed.

## Limits and next step

Single focus occurrence, typed literal ports, binary context heads, empty scope, four/six source ceiling and fixed scheduling credit are still supplied. Cut alignment competitors are bounded, ranked by observed operand position agreement and cut count; failed candidates are actually checked and costed but there is no learned allocation across them yet. Inherited-exhaustion cold fallback and nonempty scoped cuts remain deferred; original cold producer policy is unchanged. The independent unseen custody gate is still unmet. The 48-cut pool target stops admission at bundle granularity (a final bundle can cross it), no effect on this three-cut panel. Source intake in this tranche accepts single, whole-graph and cut origins, not all older induced origin kinds. Next: multi-open occurrence/dependency graphs, typed structural residual sources, measured allocation and cold fallback, and an independently selected panel.
