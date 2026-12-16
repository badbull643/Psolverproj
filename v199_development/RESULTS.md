# V199 — checked case construction expands actual evaluation reach
## Decision
**Pass the predeclared gate.** Retain V199 as a strong evaluation candidate alongside unchanged V196/V197 and V198 construction research. Stop dedicated disjunctive/fibre tuning; move to another unsolved proof family. Four matched gains, zero losses, checked compositional proofs across five aggregate operators. This is not general mathematical reasoning solved: all four *newly solved* tasks are counts, whilst the other four aggregate families already had working methods. The same-author fresh cohort deliberately exercises the capability; not blind or independent.
## Frozen experiment
Source commit 12e2a49b66f398309810385704cdaa6a1ce03865; independent input/oracle freeze a50360fe20a7264e252b6737d91f23bfbea6b039. 159 tests passed. 904 requested cold runs returned, 863 independently checked correct, 41 unresolved, zero wrong claimed answers, replay errors, external watchdogs, or nonzero process exits. Every paid ledger reconciles. Source, harness, library and fresh input SHA256 verified before and after. Independent oracle executed only after all workers. Exact old control scope and inputs retained.
| Cohort | V196 shared | V197 learned | V199 checked case |
|---|---:|---:|---:|
| 284 inherited | 274/284 | 274/284 | 276/284 |
| 12 new literals | 10/12 | 10/12 | 12/12 |
| All 296 | 284/296 | 284/296 | 288/296 |
| Matched gain/loss vs V197 | — | — | +4 / -0 |
| Total paid | 10,653,881 | 10,736,850 | 9,067,932 |
| Total cold CPU seconds | 132.748 | 140.282 | 135.312 |
| Checked case root | 0 | 0 | 14 |
Primary arms 888 runs, 856 checked; secondary 16 runs, 7 checked. Secondary is *not* a full-corpus control. The four matched gains occur against both V196 and V197, each previous arm exhausted 300000:
| Input | Result | V199 paid | Replay paid |
|---|---:|---:|---:|
| V194 fresh 12 | 545 | 37,817 | 5,820 |
| V195 fresh 09 | 799 | 26,148 | 7,483 |
| V199 fresh 01 | 4,776 | 70,756 | 21,325 |
| V199 fresh 06 | 554 | 91,451 | 18,118 |
All four gains fail case-only at the common 300k cap. V196/08 and V197/07, which already solved, fall from 115369/190238 V197 work to 24701/19217. No old input loss; no new construction gain. 
## Cross-family checked programs
Four inherited and ten fresh accepted case roots, all 14 attempted constructs accepted; 31 live leaf proofs (plus explicit existence checks on live optimum branches). Every tree independently reconstructed from input and checked; no fitted case programs. New exact aggregate proof composition handles direct counts, sum (including negative score), existence=false, min/max (including skipped empty optimum branch V199/10 with independently checked exists=false), scalar NOT-of-AND, nested OR under AND, three branches, 3D product. Cases 11 (conjunctive count) and 12 (real maximum) unchanged legacy behavior.
| Fresh | Aggregate | Correct answer | V197 paid | V199 paid | Case proof |
|---|---|---:|---:|---:|---|
| 01 | Count | 4776 | 300000 (unresolved) | 70756 | yes |
| 02 | Total | -30295229 | 157965 | 36360 | yes |
| 03 | Minimum | -252755 | 9867 | 37788 | yes |
| 04 | Maximum | 435 | 155776 | 50536 | yes |
| 05 | Exists | false | 147060 | 72542 | yes |
| 06 | Count | 554 | 300000 (unresolved) | 91451 | yes |
| 07 | Count | 43 | 5106 | 9685 | yes |
| 08 | Total | 1005 | 22228 | 48783 | yes |
| 09 | Count | 1565 | 36506 | 49150 | yes |
| 10 | Minimum | 5 | 255803 | 17181 | yes |
| 11 | Count (control) | 196 | 16316 | 16867 | no |
| 12 | Real max (control) | 38 | 1612 | 1612 | no |
Fresh proof events, generated trees, child programs and exact certificates in each answer.json; separately reconstructed proof results in replay.json.
## Ablation and economics
On 16 predeclared tasks, full V199 16/16, case-only 7/16 (1/4 old, 6/12 new), five case roots. The nine failures are V194/12, V195/09, V196/08 and V199/01–06. No extra budget in either arm. V194 restriction helps precisely when naive individual branch carriers remain excessive.
V199 vs V197: total paid -15.54%, old -8.18%, fresh -64.30%; cold CPU -3.54%, old -1.16%, fresh -37.61%. Vs V196 paid -14.89%, CPU +1.93%. Individual V199 paid vs V197: 10 lower, 203 same, 83 higher; 10/14 accepted case roots lower, four higher (fresh 03, 07, 08, 09). Fresh suite deliberately targets OR and disproportionately contributes. No implication of universal speedup or bit-complexity improvement. Case scope/ranking/meter work adds overhead even to rejected proposals. All proof outcomes, CPU/RSS and paid details in CSV and summary; no retroactive policy selection.
## Remaining open problems and next gate
Eight inherited unresolved: frontier independent sets regression_exposed D5 / regression_fresh D3; cyclic / endpoint-constrained permutation counts V191/04 and /05; 3D unequal-ellipsoid optimization V191/09; finite construction new_design/04, /10, /12. V198 treated two exposed design failures separately; V199 inherited exact V197 construction path and is not V198 combined. Do not infer remaining design failure after V198 or promote a merged engine without ablation. Recommend V200: review exact archived V172/V191 graph/frontier/path/closure proofs and failures; identify a shared sub-obligation between independent-set optimization and permutation counting before a bounded cross-family experiment. If common proof operation cannot be justified, take the 3D continuous certificate gap instead. Baseline unchanged, no further deliberate disjunction/case-ranking tuning. New supplied semantic rule not autonomous rule invention; named instances not reusable learned grammar; same author fresh not blind; no G2/Qwen claim.
