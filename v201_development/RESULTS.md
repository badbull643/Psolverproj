# V201 frozen evaluation — 16 December 2026
## Decision: demand FAIL, support PASS (separate candidates)
All 1,044 scheduled runs completed before oracle execution. 996 primary, 24 V200 targeted, 12 exact-only demand, 12 matched 2M-cap extended diagnostics. All 1,044 have zero wrong verified claims, independent replay errors, process errors, or watchdog failures. 172 tests prefreeze; parent 163. All postprimary source, harness, library, fixture and input checksums match. Max observed child RSS 187244 KiB. No change to either candidate during primary. Read PROTOCOL, THEORY, HARDCODED, ARCHIVE_REINTEGRATION, REPRODUCE, outcomes_v201.csv and all per-run records inside complete archive.

| Primary arm | Inherited (312) | New (20) | Total (332) | Paired gains/losses vs V199 | Paid | Cold CPU s | Replay paid | New proof roots |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| V199 | 304 | 15 | 319 | — | 10601205 | 158.42 | 3346708 | — |
| V201 demand | 299 | 15 | 314 | 0 / 5 | 11985316 | 165.09 | 2818621 | 19 |
| V201 support | 305 | 19 | 324 | 5 / 0 | 10592300 | 163.03 | 3353196 | 8 |

Demand: 19 actual checked constructed demand-root proofs (15 inherited, 4 fresh), 7/8 finite fresh same as V199, 0 additional solves. Examples fresh 04,06,07,08: paid 31479,6548,8237,24412 vs V199 39073,7207,12871,41564. Fresh 04 has 102 weaker demands, 54 reused demands; 08 has 9 weaker and 127 reused, 79 product instructions. These are real mechanism activations, not coverage improvement. Five paired losses due paid cap: regression_exposed/S5, regression_fresh/S3, v190_fresh/06, v190_fresh/10, v191_fresh/07. No historic hard recovery at 300k or 2M. Reject as default; do not tune this direct recursive program repeatedly. Exact-only 7/8 finite fresh, 0/4 hard; weaker demands improve certain costs, not coverage.

Support: all five new recoveries use proof/support-evaluate and exact replay, no losses. Three inherited and five fresh support roots total. Four new gains are 3/4-dimensional, differently constrained, including minimum and mixed affine/quadratic, and one known historical test.

| Case | Value | Paid | Replay paid | Form |
|---|---:|---:|---:|---|
| v191_fresh/09 (exposed) | 98 | 5064 | 1011 | historical previously unsupported |
| v201_fresh/09 | 90 | 5722 | 1246 | 3D, two quadratic guards |
| v201_fresh/10 | -48 | 7522 | 1538 | 4D minimum, two quadratic guards |
| v201_fresh/12 | 56 | 6590 | 1476 | 3D, three quadratics including cross term |
| v201_fresh/13 | 44 | 7127 | 1645 | 4D, two quadratic and affine guard |

All 8 continuous fresh and all 4 broad fresh controls solved by support; 7/8 finite fresh. Fresh 16 also used new support root, already solved by V199. Support totals +5/332 (~1.51 percentage points), +4/20 fresh, +1/312 inherited; paid -8,905 vs V199, cold CPU +4.61 s (~2.91%). Different paid/native CPU units and coarse numeric/symbolic charging mean cost comparisons are not portable. PASS according to predeclared thresholds, not universal solver or independent blind evidence. Recommend support-only branch for next research baseline after review; no combination with failed demand.

## Secondary comparisons
V200 16/20 fresh (+1 vs V199, count 81698 on V201/01 with paid 159605, independently replayed); 0/4 old hard at 300k; 7 actual dependent roots. This is narrow positive transfer from rejected V200, not a V200 primary gate rerun or evidence to merge it. The one open fresh case for support is V201/01. Exact-only demand 7/8 fresh, 0/4 hard. Extended 2M results:
| Hard case | V199 | V200 | V201 demand |
|---|---|---|---|
| regression_exposed/D5 | fail | fail | fail |
| regression_fresh/D3 | fail | fail | fail |
| v191_fresh/04 | fail | 4436304 (1222403 paid) | fail |
| v191_fresh/05 | 269039393 (1408192 paid) | fail | fail |
All four primary budgets 300k; all fail in all tested arms. Extended 2M results are diagnostics, not primary gain. No proof of infeasibility or intrinsic hardness from cap exhaustion.

## Integrity and limitations
Cases and oracle authored by the same research agent after corrected local source freeze; several continuous cases deliberately have rational support witnesses, so this is targeted transfer, not independently generated blind evaluation. Historical V191/09 was exposed during development and its answer known, not supplied as runtime witness. New continuous family borrows existing V191 theorem and exact checker; proposer is bounded SLSQP and rational reconstruction plus exact stationarity solver, not autonomously invented mathematical operations. Inner demand program steps use compact interpreter and shared semantics, not a B arena node per instruction. Exact proof replay uses independently instantiated producer-free verification against original input, with shared semantic kernels, not a separately developed formal verifier. No claim to full G1, G2, Qwen, arbitrary mathematical semantics, general negotiation, or cross-task knowledge acquisition. Fixture-copy setup mistake before source freeze is retained; restored archived bytes before authorship and primary, no solver modifications. Freeze is local Git, remote publication follows evaluation by user approval. Whole repo history traversal and old repository-wide verification not performed; actual parent archive and relevant historical source retrieved and verified as documented, not every historical file.
