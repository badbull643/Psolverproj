# V200 — direct recursive dependent-subtask attempt
**Disposition: fail promotion gate, retain proof research.** V200 tests the user's explicit request to attempt general reasoning directly using the V192 subtask mechanism. It genuinely constructs and checks dependent mathematical subtask tables, including global all-different resource constraints; no general reasoning completion claim. Main solve coverage declines by three, fresh coverage ties. The higher-budget cyclic permutation recovery is a real new reachable proof in the secondary experiment, but the matched endpoint permutation is lost. Do not promote V200 or tune graph layout/thresholds repeatedly.
## Frozen verification
163 unit tests pass, including independent replay across five aggregate kinds, invalid source and partition tampering, full-resource complement and empty optimum. Implementation and protocol committed locally before fresh authoring (f3b88da39a137ab9dff7805d73b9c5f07311819c); literal/oracle freeze 45bf3ba1ef88a285079eff2efe1e2c5cf788f715. Complete freeze Git history in local_freeze.bundle; remote publication approved after primary, not falsely represented as a remote prefreeze. All frozen manifests verified before and after. 652 cold runs returned, 623 independently checked/reference-correct, 29 unresolved, zero incorrect claims, replay errors, process failures, watchdog kills or unreconciled paid ledgers. All 296 parent inputs exact; 16 new same-author literal problems not blind. Independent reference only after workers finished.
| Primary (common 300k cap) | V199 | V200 recursive |
|---|---:|---:|
| Inherited | 288/296 | 285/296 |
| Fresh | 16/16 | 16/16 |
| Total | 304/312 | 301/312 |
| Matched gains/losses vs V199 | — | 0 / 3 |
| Accepted dependent roots | 0 | 24 |
| Paid work | 9,845,953 | 10,087,695 |
| CPU seconds | 156.263 | 159.828 |
Matched primary cost +2.45% paid and +2.28% CPU overall; fresh paid -20.67% (778021 to 617231) and CPU 7.483→7.707 seconds (+2.99%). Old paid +4.44% (9,067,932→9,470,464). Budget proxy differs from CPU; fresh deliberately designed for relational scope, baseline already solved all; no new fresh mathematical coverage. Three paired losses:
| Input | V199 paid | V200 paid | Result |
|---|---:|---:|---|
| regression_exposed/S5 | 296724 | 300000 | unresolved |
| regression_fresh/S3 | 139159 | 300000 | unresolved |
| v190_fresh/06 | 220255 | 300000 | unresolved |
Multilane contenders share one ledger; work logs preserve competing failures. No retroactive rescue/policy change. V200 lacks a verified lower-cost allocation policy; regression is real.
## Actual dependent proof transfer
24 independently replayed root certificates, 15 inherited and 9 fresh. V192 B dispatcher recursively opens and checks task/interface(model,subset), names mathematical table definition, binds every disjoint child proof, computes exact boundary and crossing relations, preserves global resource only after complete-pair distinctness proof. Earlier proofs return scalar; the new subtask returns an exact finite function of boundary values, so connected constraints can be composed without asserting independence. All table entries reconstructed by checker. No separately budgeted root or child solver. Internal checked-subtask counts (including incomplete attempts) 2637 in primary V200, 14082 exact compatible projection memo hits, 170307 accumulated interface rows. These are local checks, not 2637 independently replayed root results; all 24 accepted root proofs were independently replayed. Interface reuse is per exact task/context, not learned reusable cross-problem theorem. 
| Fresh | Aggregate | Answer | V199 paid | V200 paid | Dependent root |
|---|---|---:|---:|---:|---|
| 01 | Cyclic permutation count with parity | 13510 | 136055 | 56816 | yes |
| 02 | Endpoint permutation count | 90831 | 73487 | 110219 | no (old) |
| 03 | Nonadjacent permutation count | 665280 | 113297 | 55787 | yes |
| 04 | Alternating relation permutation count | 45944 | 35684 | 52832 | no (old) |
| 05 | Maximum subset | 14 | 78643 | 30329 | yes |
| 06 | Maximum subset | 22 | 146501 | 134582 | yes |
| 07 | Weighted maximum subset | 64 | 36055 | 52022 | yes |
| 08 | Irregular pair-conflict maximum | 19 | 7123 | 6990 | no (old) |
| 09 | Sequence count | 420432 | 53830 | 31899 | yes |
| 10 | Sequence maximum | 42 | 38065 | 28865 | yes |
| 11 | Sum of sequence scores | 4140720 | 12118 | 8802 | yes |
| 12 | Odd cycle existence | false | 6787 | 7434 | yes |
| 13–16 | Integer disjunction, real max, global statistic, integer conjunction controls | see CSV | see CSV | see CSV | no (old) |
Five aggregate kinds supported and directly unit tested (count/total/exists/min/max); four operators win fresh primary roots, no min-winning fresh example. Fresh signed total scores include negative contributions even though sum positive. No new unsolved fresh recovery because V199 solved every fresh literal.
## Chain vs recursive ablation (20 targeted tasks)
Both solve 16/20 (all 16 fresh, none of four hard exposed); recursive 9 new-form roots, chain 6. On these same 20, recursive paid 1,817,231 vs chain 2,157,457 (-15.77%); CPU about -3.08%. No solve rate gain attributable to recursive partition choice vs single-variable chain. 
## Matched extended diagnostic
Both arms same 2M paid, 20 sec, 25 sec watchdog; not primary gate.
| Input | V199 | V200 recursive |
|---|---|---|
| regression_exposed/D5 | unresolved 2M | unresolved 2M |
| regression_fresh/D3 | unresolved 2M | unresolved 2M |
| V191/04 cyclic permutation | unresolved 2M | **4436304** certified at 1222403 |
| V191/05 endpoint permutation | **269039393** certified at 1408192 | unresolved 2M |
V191/04 root certificate independently replayed in 578982 paid. 23 real named B subtasks; 12 leaves, peak interface table 21080 entries; 924 resource blocks, 336 exact projection memo reuses. This is the first V200 new checked outcome beyond matched V199 in this experiment, not a 300k gain. 1/4 each, cost -2.51% V200. Both historic subset problems remain open even at common 2M.
## Negative evidence and next direct attempt
Original prefreeze attempt and one substantive retry retained; all four exposed historical failures still unresolved at cap. Eager boundary table materialization is the main limitation: depending on query, many rows are built that the parent never needs; even exact compact proof DAGs can require a large interpreted table. The fixed structural split heuristic and competition consume budget. There is no learned policy, cross-problem reusable operation construction or full G1 generality; user-supplied direction, implementation and mathematical rule explicitly human supplied. Independent scorer is separate from root checker, but root replay shares trusted semantic algebra/table kernel; not formally verified kernel implementation.
**Next direct trial:** replace the eager whole-interface obligation with a demand-indexed residual obligation: parent asks for only the boundary projections/conditions it needs and the subtask may use any existing checked operation to discharge the exact requested result. Treat failures, child obligations and outputs as ordinary B proof-program objects, not graph-family routes; reuse the V191 suspend/resume agenda, V194 actual missing premises, V197 proof cut extraction, V199 case composition, V198 construction, and V200's exact dependency semantics. Aim for end-to-end construction/reuse of a typed proof program, not more graph order, bitset, or table indexing tuning. Keep V199 stable; V198 separate until a matched combined evaluation. Predeclare a hard stop/advance gate on same old failures and independently sourced postfreeze diverse cases (if available; otherwise labelled same-author). If on-demand recursion cannot demonstrate reach, archive it and go to continuous exact optimisation or a different genuine missing proof law. General reasoning cannot be called complete on the present evidence.
