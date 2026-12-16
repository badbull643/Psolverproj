# V202 frozen removal and recovery — 16 December 2026
## Decision: removal PASS, new transfer PASS, acquired-plan reuse PASS
724 cold runs (688 primary, 36 targeted secondary), all completed before reference execution. No intervention. All 724 have zero incorrect verified answers, certificate replay errors, process failures, watchdog failures or scored ledger errors; postprimary hashes matched. 178 tests prefreeze (172 inherited + 6 new). Max recorded child RSS 104680 KiB. Primary matched V201 support vs V202 construct (empty cone plan library), physically absent V201 support files in every V202 cold worker, as verified in every process record. All 332 inherited exposed, 12 same-author targeted fresh, not independently blind. 
| Primary arm | Inherited (332) | Fresh (12) | Total (344) | Gains/losses | Paid | Replay paid | CPU s | Actual native new roots |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| V201 support | 324 | 5 | 329 | — | 10630235 | 3361662 | 165.80 | 8 support |
| V202 construct | 324 | 11 | 335 | 6 / 0 | 10657313 | 3367492 | 175.07 | 20 ordered |
All 5 previously recovered V201 problems solved by actual new ordered proof, not inherited route. V202 removed arm fails all five, V202 construct restores all five; no inherited paired losses. This rules out mere fallback as the explanation for these gains.
| Exposed case | Answer | Removed | V201 paid | V202 construct paid | V202 replay paid | Reuse-only paid |
|---|---:|---|---:|---:|---:|---:|
| v191_fresh/09 (acquisition) | 98 | fail | 5064 | 5850 | 1249 | 5708 |
| v201_fresh/09 | 90 | fail | 5722 | 6579 | 1489 | 6435 |
| v201_fresh/10 | -48 | fail | 7522 | 8589 | 1839 | 8399 |
| v201_fresh/12 | 56 | fail | 6590 | 7738 | 1759 | 7440 |
| v201_fresh/13 | 44 | fail | 7127 | 8391 | 1950 | 8049 |
| v201_fresh/16 (already solved before support) | 20 | pass | 5477 | 6501 | 1536 | 6231 |
## New transfer
| Fresh | Form | V201 | V202 | Value | V202 paid | Reuse paid |
|---|---|---|---|---:|---:|---:|
| 01 | nonaffine objective, two quadratics | fail | ordered | 10 | 3930 | 3811 |
| 02 | 3D nonlinear minimum, two quadratics | fail | ordered | -22 | 5542 | 5379 |
| 03 | degree-four guard, affine objective | fail | ordered | 3 | 3413 | 3347 |
| 04 | fourth-power scalar objective/guard | pass | ordered | 16 | 1623 | 1580 |
| 05 | degree-four cross-term objective | fail | ordered | 9 | 3000 | 2999 |
| 06 | equality-constrained quadratic objective | fail | ordered | 3 | 2489 | 2349 |
| 07 | mixed quartic/quadratic objective | fail | ordered | -5 | 2988 | 2987 |
| 08 | mixed quartic cross-term, quadratic and affine guards | fail | fail | ref 6 | 3119 | 2962 |
| 09–12 | broad controls | 4/4 | 4/4 | — | — | — |
V202 targeted 7/8 vs V201 1/8, all controls preserved. 12 ordered roots inherited, 8 fresh including two already solved. Six paired fresh gains and zero losses, distinct objective/guard forms; not independent blind evidence. No novel inherited coverage beyond V201.
## Acquired plan used without composition search
Acquisition only exposed v191_fresh/09 (paid 5850, acquisition proof replay 1040). Recipe name ordered-cone-157709de1df3743102fe, primitive generator footprint [assumption,square], no witness or answer in library. Replay of origin certified proof before library construction. In reuse-only every proof independently synthesized and checked from original input, enumeration disabled and ledger checked. 6/6 exposed matched (includes acquisition task, excluded for transfer), 11/12 fresh. 14 checked library-hit root proofs, 8 fresh, including all 6 new gains. Five non-acquisition exposed roots. Removed-only control 1/6 exposed, 5/12 fresh; total 6/18 vs reuse 17/18. Cold construct 20 accepted ordered roots: 11 mixed, 8 square-only, 1 assumption-only; recipe derived from checked footprint, not arbitrary learned program. Costs: primary +27078 work (+0.255%), +9.27 cold CPU seconds (+5.59%), +5830 replay paid; new proof is not cheaper on the five historic wins. No efficiency claim. Reuse bypassed plan enumeration but retained the general constructor, runtime synthesis and old routes.
## Precisely what is still blocking
Fresh 08 is especially revealing: all tested arms fail. Exact independent reference after run: f=4x+2y-(x-y)^4, x²+y²<=2, x<=1, attainable at (1,1). The existing elementary proof language can express the certificate:
    6-f = (2-x²-y²) + 2(1-x) + (x-1)² + (y-1)² + (x-y)^4.
Every term on right is nonnegative on original domain, and equality holds at (1,1). Cold constructor rejected square-only ("no elementary square extraction"), assumption-only and mixed ("coefficient obligation unsolved"); reuse-only rejected mixed after one point proposal. The supplied square extraction can do quadratic completion, even-monomial sums, or a single exact square factor, but cannot recursively split this sum of mixed-degree squares. This is a concrete separation between proof expressivity and proposal mechanism, not a mathematical impossibility or a budget-exhaustion claim. No repair during frozen run. This is the next removal target: replace fixed extraction alternatives by compositional search driven by residual coefficients, with certified subgoals, reuse existing typed generalization/cut mechanisms instead of hardcoding this particular identity.
## Honest scope and provenance
Deleted specialized V201 active route in worker files (200 source lines retained in archive for baseline), added 368 lines generalized ordered calculus/engine; this is NOT a net reduction in implementation size or proof-rule count, nor removal of all old predefined mechanisms. All old V199 routes remain, including older V191 dual rule. The new B bridge and grammar plus generic coefficient solver/square proposal methods are still supplied. Three candidate generator combinations, not unbounded invention of new mathematical semantics. One reusable plan is a parametric proposal recipe, not learned executable universal theorem, and simpler than V128/V131 certified generalized proof fragments. All proofs use exact rational arithmetic, no numeric tolerance in proof, but witness proposals and native algebra use coarse charging. Replay is producer-free but shares semantic kernel; not a second formal verification implementation. Chosen post-freeze fresh tasks are same-author targeted, some constructed with known rational witnesses; not independent blind or G2. Whole historic repository not reread file by file/global archive verify not rerun; exact parent archive + relevant historical sources verified, documented. User explicitly approved branch publication after evaluation, freeze local Git chronology preserved. No claim arbitrary reasoning solved.
