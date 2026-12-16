# V195 — partially bound B capability contracts, 15 December 2026

**Successful capability transfer, negative default-promotion result.** 
V195 is a direct continuation of V194 and the archived V189/V190/V130
mechanisms. It exposes the original fibre instruction as a B contract
with an unbound coordinate, generates actual premise tasks, and competes
on the original representation and a checked restricted representation.
The improved certificate is produced from scratch, not seeded by a known
slot/answer/program. The V189 mathematical primitive is unchanged.

Source freeze ce5aa9ae7a8fb61826f9047087315c0d1d0c0440; input freeze
bc1d66bd6b854ebcaad40a96b6b35fe5bb640c65. All 31 new source/input
blobs matched local Git object IDs before primary. 145 unit tests passed.
550 cold isolated runs, 513 exact checked results, 37 unresolved, **zero
incorrect certified claims, replay errors, watchdog failures or nonzero
exit codes**. All source/harness/input/library manifests passed before and
after primary. Fresh is same-author targeted, not a blind independent
holdout.

| Cohort | V194 guided | V195 retained | V195 serial | V195 original-only |
|---|---:|---:|---:|---:|
| All 240 exposed | 230/240 | 228/240 | 2/3 targeted | 1/3 targeted |
| 16 new targeted/control | 15/16 | 15/16 | 15/16 | 7/16 |
| Matched 256 | 245/256 | 243/256 | 17/19 total controls | 8/19 total controls |

| Cohort | V194 guided paid | Retained paid | Serial paid | Original-only paid |
|---|---:|---:|---:|---:|
| Exposed | 7,777,251 | 12,075,905 | 396,716 (3) | 725,114 (3) |
| Fresh | 721,340 | 819,837 | 791,867 | 2,980,112 |
| Matched | 8,498,591 | 12,895,742 | — | — |

Retained has 50 native fibre certificates on exposed cases (25 after
refinement), and 10 fresh (9 after refinement); 60 total, 34 transported.
Retained worklets actually resumed 3,488 times across 256 cases, with 1,171
concrete offers. These are operation/event counts, not distinct theorems.
Serial fresh yields 11 fibre certificates, 9 transferred. Fresh CPU
seconds V194 8.429, retained 6.360, serial 6.099, original-only 9.026.
Matched CPU 121.352 vs 119.058. Paid is heterogeneous operation budget,
not a complexity theorem or wall time.

## Exposed target and controls
| Case | V194 guided | Retained | Serial | Original-only |
|---|---:|---:|---:|---:|
| V188 breadth 16 (answer 3725) | open 300,000 | 141,852 | 77,263 | open 300,000 |
| V193 fresh 15 (answer 12) | 24,918 | 19,453 | 19,453 | 125,114 |
| V194 fresh 12 disjunction | open | open | open | open |

The target certified original task using V194's checked carrier chain and
V195's native fibre premise with the same capability contract. Independent
checker cost 66,823 retained and 66,826 serial. Compared with V194's cap,
retained solved in less than half the budget; serial required roughly a
quarter. These differences are not comparable to a V194 successful solve
because V194 was unresolved. Serial outperforms the retained scheduler
on the target and on total fresh paid. The benefit is checked restriction
plus explicit fibre applicability, not evidence for the new scheduler.
Original-only fails the target and eight fresh cases recovered by refined
routes (ablation also removes old V194 refinement; not a pure isolation).

## Failure disclosure
Three exposed losses (regression_exposed S5, regression_fresh C3,
v191_fresh 06) and one gain (V188 breadth 16). Fresh same 15 solved by
all V194/retained/serial; fresh #09 disjunction unresolved by all.
Exposed paid +55.3%; fresh paid +13.7%; matched +51.7%. Do not promote
V195 as default. The contract output is a single evaluation-shaped hole,
not a general theorem language. Direct lowering admission is eager and
expensive, including apparently unrelated carriers. Three exposed losses
used up work before successful inherited route could run; fresh #13
permutation rose from 3,433 to 203,114. See diagnostics/ADMISSION_FAILURES.md
and raw runs. V194 fallback is still synchronous and not a fully integrated
agenda. No automatic generalized contract/lemma learning, disjunction
decomposition or self-application achieved. No change to frozen source
after primary. Keep V194 as better default and V195 for its demonstrated
B-native proof functionality.

## Next research
V196: V132-style conservative type/rigid structure screening before
lowering, coupled with V190 shared metered agenda across B and inherited
routes (not upfront fixed reservation). Make lowering itself resumable.
Re-use V128 and V131 guarded contract discovery and recurrent sub-DAG
validation to learn constructed contracts rather than declare more
capabilities. Validate removal/reconstruction of a nonprimitive contract;
include permutation, the three regressions, V188 recovery and fresh
independent controls. Require zero regressions and no needless admission
overhead before promotion. Consider disjunction union/inclusion-exclusion
as a checked alternate representation, preserving non-disjoint overlaps.
