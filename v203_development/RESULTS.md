# V203 result: B-native recursive square proof construction

## Verdict
Substantive recovery, transfer and mined-wrapper reuse in the corrected audit; **original frozen scoring gate technically failed because of a B interning counting bug**. No change to solver, inputs, references, certificates or runs after source freeze. The correction is post-primary, not a prospective pass. See diagnostics_v203/SCORER_CORRECTION.md and the retained original/corrected outputs.

| Arm | All | Inherited V187–V202 (344 primary) | V203 fresh (12) | Wrong / replay errors (corrected) | Paid work | Cold worker CPU sum (s) |
|---|---:|---:|---:|---:|---:|---:|
| V202 ordered | 339/356 | 335/344 | 4/12 | 0 / 0 | 10710972 | 185.70 |
| V203 construct | 347/356 | 336/344 | 11/12 | 0 / 0 | 10862211 | 186.04 |
| V203 no-recursion | 5/22 | 1/10 targeted | 4/12 | 0 / 0 | 172986 | 16.45 |
| V203 mined-only | 21/22 | 10/10 targeted | 11/12 | 0 / 0 | 208935 | 16.07 |

756 cold runs, no process/watchdog failures. Eight paired gains, no paired losses; actual V203 recursive root in 28/356 (20 inherited + 8 fresh), 58 task-bound square-step proofs, 28 nonnegative-linear proofs, 28 zero base proofs; 194 equal-ring task-bound proofs across all successful construct records (includes other routes). Mined-only: 18 actual recursive roots, 17 with mined wrapper applications, 39 square steps/39 mined wrapper applications. Acquisition from 8 distinct exposed source missions, 21 fragments, 4 groups, 4 schemes; source paid 75,954, acquisition paid 41,374 (separate from cold inference). Same-arity schemes with checked boundaries, not learned arithmetic primitives. No-recursion permits zero base only. Baseline replay paid 3,375,189; construct 3,429,196 (verification separate from inference). Paid work +1.41%; CPU +0.18% aggregate (not a throughput guarantee).

Original frozen scorer: ordered 339/356; construct 329/356 (325/344, 4/12); no-recursion 5/22; mined-only 7/22. 32 original erroneous audit flags (18 construct, 14 mined). Independent exact certificate replay succeeded and matched reference before all 32 assertions. Counting unique interned proof bodies rather than full task-bound applications caused the error. Fully preserved original output, corrected analysis and diff; all 32 explained, zero remaining wrong claims or replay errors in corrected audit. Both 184-test pre/post suites pass; source/input/library/harness hashes unchanged.

## Recovery / transfer
V202/08 exact 6, corrective recursion 3 checked square steps, paid 9,683 (+3,222 replay); V202 fails at 3,119 paid, no-recursion fails; mined-only succeeds with 3 applications of B-cut-1c2982c05f1b5b4e7a15 (10,537 paid +3,222 replay). Inherited gains: this one only. Fresh cases 01–07 all newly solved (exact 11,5,7,12,6,3,2); paid 8,321/19,830/9,356/19,360/9,676/9,840/9,374. Different degrees and forms. All four fresh controls solve in both arms. Remaining V203/08 Motzkin-type challenge unsolved in all modes; restricted square grammar and candidate search do not establish general nonnegativity. For the 10 exposed ablation cases, mined reuse also succeeds on V202/03,05,06,07 outside sources. No G2 or independent blind transfer claim.

## Interpretation
Remove V202 fixed extraction alternatives, not add a larger menu. B actual tasks/terms/candidates/coefficients/subproofs/equalities, V192 ring verifier, V197 connected-cut instantiation. B proof DAG interning is intentional; audit full (task,body) proof objects. Still native: literal/numeric/SymPy proposal and host plan orchestrator, static operation registry, sparse backend, legacy V199/V191 and inherited proof IR. Not all B; not a learned universal prover or complete SOS solver. Restricted leading obstruction is a fact about the restricted grammar, not proof of global negativity. The frozen experiment records 33 restricted leading obstructions in construct and 13 in mined-only attempts. All raw records incl unsuccessful cases and checks included in archive.

Follow-up: replace native fixed orchestration with B-defined capabilities and explicit candidate/continuation/dispatch tasks under a frozen deletion ablation; then migrate major surviving legacy routes in B. Preserve verified primitive host arithmetic and proposal-only numerical adapters, account for their work, avoid problem-specific Motzkin rules. Evaluate same-author gains separately from independently authored blind transfer. Main/default remains unchanged.
