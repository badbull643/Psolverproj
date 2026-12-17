# CP55 — repeated-open occurrence frontiers: exposed matched results

Locally frozen before benchmark launch; GitHub publication was attempted but not confirmed. No remote CP55 freeze/branch claimed. The exact source patch was applied to the CP54 snapshot and all 78 files matched the staged manifest.
Strict source SHA-256: `8501b8b2fd9c942353260dc64f415c0715fedd0a4d6fade6dc9130d6bf14c5fc`. All three source images identical. The proof_rules.py, scoped_proof.py, elementary.py and cold_runtime.py bytes match CP54. The panel is developer-selected/exposed, not independently held out.

## Matched original claims

| Arm | Certified | Matched branch paid | Matched total branch paid | Full session paid | Ticks |
|---|---:|---:|---:|---:|---:|
| cp55-control | 2/16 | 27,281,511 | 27,382,062 | 27,425,466 | 84,131 |
| cp55-no-count | 2/16 | 22,554,231 | 22,654,645 | 22,697,583 | 84,131 |
| cp55-occurrence | 10/16 | 10,345,693 | 10,398,691 | 10,408,533 | 36,847 |

Full CP55 matched branch paid reduction vs CP54: 62.08%; vs no-count: 54.13%. CP54 and no-count each generated one extra bounded practice branch (27,522 and 27,525 paid respectively); excluded from matched original claims, retained in full session totals. Eight additional certifications are repeated-focus branches; both controls certify only single-focus sanity branches. No-count gets a scheduling/search economy gain without additional certification. Paid is deterministic metered work, not wall time.

| Original claim | Mode | CP54 paid/status | No-count paid/status | CP55 paid/status |
|---|---|---:|---:|---:|
| exists(x, integers(0, 100), x+x==74) | train | 1,886,358 / bounded | 1,882,886 / bounded | 29,722 / certified |
| exists(x, integers(0, 100), (x+5)+(x+9)==108) | train | 1,461,245 / bounded | 1,352,270 / bounded | 143,467 / certified |
| exists(x, integers(0, 100), 165==(x+x)+x) | cold | 1,415,082 / bounded | 1,411,914 / bounded | 21,408 / certified |
| exists(x, integers(0, 100), 165==(x+x)+x) | candidate | 1,383,837 / bounded | 1,383,480 / bounded | 49,515 / certified |
| exists(x, integers(0, 100), (x+7)+(x+7)==112) | cold | 1,480,575 / bounded | 1,476,860 / bounded | 85,518 / certified |
| exists(x, integers(0, 100), (x+7)+(x+7)==112) | candidate | 1,425,056 / bounded | 1,400,517 / bounded | 90,825 / certified |
| exists(x, integers(0, 100), (x+x)+(x+x)==148) | cold | 1,425,770 / bounded | 1,424,673 / bounded | 45,894 / certified |
| exists(x, integers(0, 100), (x+x)+(x+x)==148) | candidate | 3,167,842 / bounded | 3,160,545 / bounded | 74,079 / certified |
| exists(x, integers(0, 10), x+x+x==165) | cold | 1,419,531 / bounded | 1,417,112 / bounded | 1,397,825 / bounded |
| exists(x, integers(0, 10), x+x+x==165) | candidate | 1,382,014 / bounded | 1,381,984 / bounded | 1,572,402 / bounded |
| exists(x, integers(), (x+2)*(x+2)==49) | cold | 3,986,873 / bounded | 1,848,193 / bounded | 1,907,429 / bounded |
| exists(x, integers(), (x+2)*(x+2)==49) | candidate | 3,923,308 / bounded | 1,743,543 / bounded | 1,864,569 / bounded |
| exists(x, integers(0, 100), ((x+4)+(x+11))+x==159) | cold | 1,544,387 / bounded | 1,435,445 / bounded | 1,518,157 / bounded |
| exists(x, integers(0, 100), ((x+4)+(x+11))+x==159) | candidate | 1,343,592 / bounded | 1,198,744 / bounded | 1,477,050 / bounded |
| exists(x, integers(0, 100), x-17==35) | cold | 17,556 / certified | 17,568 / certified | 17,568 / certified |
| exists(x, integers(0, 100), x-17==35) | candidate | 18,485 / certified | 18,497 / certified | 50,265 / certified |

## Actual consumed constructions

Training sources were discovered from actual checked root proofs: x+x=74 produced (74/2); (x+5)+(x+9)=108 produced ((108-(5+9))/2), after an earlier inherited candidate was refused. They publish two occurrence origins and no linear fragments. No witness was supplied to the worker. The two source count leaves were structural cardinality of the exact focus-path group, not a literal constant or symbolic coefficient.

| Candidate transfer | Actual construction | Cold search paid | Inherited search paid | Reduction | Cold / inherited branch total paid |
|---|---|---:|---:|---:|---:|
| exists(x, integers(0, 100), 165==(x+x)+x) | `165/3` | 12,960 | 7,522 | 42.0% | 21,408 / 49,515 |
| exists(x, integers(0, 100), (x+7)+(x+7)==112) | `(112-(7+7))/2` | 46,638 | 17,618 | 62.2% | 85,518 / 90,825 |
| exists(x, integers(0, 100), (x+x)+(x+x)==148) | `148/4` | 14,547 | 8,953 | 38.5% | 45,894 / 74,079 |

All three inherited transfer winners used real training origins. Two change focus cardinality (2→3 and 2→4), and two targets have a repeated non-focus open subexpression. The latter expose additional shared-group count ports but these additional ports are NOT consumed by the winning recipes. Search work falls; end-to-end branch paid rises on these three easy cold successes because lineage re-admission and preparation cost dominate. Global result primarily reflects solving branches previously bounded, not amortized transfer savings.

## Failing cases and post-run diagnostic

Incompatible bounds, nonlinear shared multiplication and the three-open two-offset claim are bounded in the frozen full arm (and in controls). Bounded is not a proof of nonexistence. In the triple-offset candidate branch, the exact inherited recipe ((159-(4+11))/3) was offered, but charged the local rehearsal bound while checking its body. An explicitly separate exposed diagnostic, with only the 48-slice per-candidate limit raised to 96 in a new process, replayed that same original claim in 74 search slices and 3,125 paid including the diagnostic setup and root replay. No candidate/witness supplied to that diagnostic. It is NOT added to matched totals.

## Verification

All 48 selected engineering/regression controls passed. All 14 certified original claims across three sessions replayed in fresh processes, with empty startups and exact original roots. Independent event audits reproduced all 26,403 occurrence-search slices (10,326 full + 16,077 count-disabled), including offers, request/return/refusal observations, measured costs, exact consumed task memo and catalogue origin re-admission. Eight full-arm occurrence winners (five cold, three inherited); 660 full-arm and 1,291 no-count trial refusals observed. Evaluation origins are not added to training catalogue.

## Raw evidence inventory

| Archive | SHA-256 | Bytes |
|---|---|---:|
| PSolver_CP55_control_raw_evidence.tar.gz | `4b17698bd90974e82a773682181cc85532b1b67b747ce0e806f1ef4268161ded` | 100623696 |
| PSolver_CP55_no_count_raw_evidence.tar.gz | `bd0a63808b5efc5d3d4b99226b640590a3a59369a374108c0b9bf3240e9e19f4` | 71074836 |
| PSolver_CP55_occurrence_raw_evidence.tar.gz | `6ebb758314eaece86206968546f8aca6bca6edd3020362ec1ca4b22c085d0f65` | 28592893 |

## Limits

The hand-authored adapter supplies exact B occurrence-path grouping, structural cardinality ports and role-based constructor order. It does not supply algebraic operations to invert each operator, closed-form solving, coefficients, answers or a domain loop. This is not adapter-free autonomous structural discovery. One binder, empty scope, elementary syntax, at most 8 total ports, 4 recipe leaves, 192 plans (32 inherited first), fixed scheduling credit and 48-slice candidate bound. No learned graph-allocation, reusable multi-open proof cuts, checked subterm return memoization, nested scope, or independent unseen custody. CP56 prioritizes shared checked return DAGs, learned continuation purchases, and discovering structural source-generating programs with CP55 counts disabled.
