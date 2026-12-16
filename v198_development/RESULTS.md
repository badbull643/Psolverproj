# V198: obligation-driven construction expands finite capability
**Disposition:** positive bounded construction mechanism, not a new
default overall. Keep V197/V196 stable controls. Keep V198 repair as a
tested capability; validation rejects persistent catalogue addition.
Do not tune median or difficult cut cases. Next priority: connect
constructed programs to unresolved evaluation obligations, rather than
keep extending the finite design benchmark.

## Verification
156 tests passed. 84 tasks x 5 cold arms = 420 primary runs, 374 checked
correct results (including 50 certified finite obstructions across arms),
46 unresolved; zero incorrect claimed results, independent replay
errors, process failures, watchdogs or paid ledger mismatches.
All source/harness/training/acquisition/input/library hashes rechecked;
source, acquisition and fresh inputs separately frozen in Git before
their respective phases. The exact 48 V185 cut literals restored from
Git, 12 V197 pointwise designs, 12 fresh same-author constructions
and 12 digest-selected exposed evaluation controls. Scores use independent
expanded scalar construction checks as well as inherited B/V185 replay.
No G2, independent blind holdout, universal theorem, new primitive or
full general solver claim.

| Arm | All /84 | Design /18 | Cut incl. obstructions /54 | Evaluate /12 | Fresh /12 | Solve paid | CPU s |
|---|---:|---:|---:|---:|---:|---:|---:|
| V196 supplied | 75 | 11 | 52 | 12 | 8 | 900991 | 33.284 |
| V197 learned | 75 | 11 | 52 | 12 | 8 | 923816 | 35.157 |
| V198 basis (repair disabled) | 72 | 10 | 50 | 12 | 7 | 1332042 | 35.396 |
| V198 repair, empty catalogue | 77 | 14 | 51 | 12 | 9 | 932088 | 34.542 |
| V198 repair, force all learned names | 75 | 13 | 50 | 12 | 8 | 1144939 | 34.537 |

All arms certify the 10 finite obstructions (8 old, 2 fresh).
On 12 evaluation controls the V197 and all V198 paid ledgers match
exactly (459776 aggregate); same answers. No whole 284-case rerun.
Repair adds 3 gains vs V197, 1 loss. Versus basis +5, no losses.
Actual conditional composition successfully checked on 29 tasks
(8 designs and 21 cuts, including 3 fresh: two design, one cut).
Basis has 0 such invocations. Repair did not merely rename candidates;
its original contract checker verifies full typed merged expressions.
New gain on one fresh designed pointwise task; fresh strict cuts all
arms 6/6 (two obstructions), hence no fresh cut coverage gain.

| Paired V197 failure recovered | V197 paid | Repair paid | Result |
|---|---:|---:|---|
| new_design 10 ordered pair | 30000 | 4799 | checked |
| new_design 12 absolute difference | 30000 | 4620 | checked |
| v198_fresh_design 04 | 30000 | 5451 | checked |

Fresh 04 asks construct a pair with the same sum as the inputs and
first minus second equal to their absolute difference. Live search
generated two partial leaf programs, split by a comparison and lifted
the conditional through typed tuple projections/constructor.
Post-primary interpretation (not supplied): return the inputs in
nonincreasing order using conditional pair components. Actual named
expanded body is in raw certificate
results_v198/v198_fresh_design/repair/04/answer.json. No learned
fit definition used. Exact 25 literal input rows replay. New program
also passes posthoc replacement grid, not a universal proof.

Negative paired loss cut_fresh 15, V197 verified at 11228 paid,
repair unresolved at 30000. Fixed 3/4 repair slice leaves insufficient
inherited effort; no claim of universal improvement. Prior median
new_design 04 and archived difficult cuts 04/12 still unresolved.
Relative to V197 repair all solve paid +0.90%, CPU -1.75%;
design paid -28.07%, CPU -10.27%; cut paid +43.91%, CPU +1.27%;
fresh solve paid -13.42%, CPU -6.59%. Fresh cut paid +179.87% despite
equal coverage. New row and replay units are more granular than prior
candidate-level proxy; compare both metrics, not identical calibrated
operation counts or a statistical runtime speedup.

## Actual acquisition and promotion decision
Fit frozen 5 old unresolved goals: repair 2/5, 3 unresolved.
Two named root programs formed, independently replayed. Exact names,
program bodies and provenance in repair_candidates.json and
acquisition_report_v198.json. Four actual V132 subsets incl empty,
12 exposed validation (six design/six cut), all 12/12:
empty 55615 paid, first 75230, second 67246, both 80691.
Zero candidate name uses in validation. Empty wins and is frozen.
All fit+validation attempts and separate certificate replay cost 426729.
Forced reuse arm is predeclared diagnostic, not selected default.
Forced reuse actually invokes both learned names on their two fit
source tasks, cheaper (2838 and 3232 paid), but no named transfer on
fresh or nonfit/validation. The empty repair arm independently
reconstructs the same content identity on fit (summary field 'used'
is identity intersection, NOT imported-name usage in repair arm).
Forced reuse loses cut_fresh 02 and fresh_design 02 vs repair with no
gains; overall paid +22.84% vs repair before acquisition. Including
acquisition gives 1571668 vs 932088, no payback.
Retain the names and provenance; do not activate this catalogue.

## Fresh outcomes and finite validity
Fresh design repair 3/6, V197 2/6, basis 1/6, forced reuse 2/6.
Fresh cuts all 6/6 (four strict cuts, two finite obstructions).
Repair fresh design 01/03/06 unresolved, no false claim.
Post-primary extended-grid diagnostic on 29 successful conditional
programs: 8 design, 7/8 with no violations (1 offending row in 139);
21 cut, 17/21 with zero implication violations (30 offending rows in
3916), 8/21 fail strictness on replacement grid (including possibly
no middle gap). This is explicitly not original-domain failure;
it proves finite-domain certification cannot be promoted as universal
truth. Fresh gain 04 passes the replacement grid. Diagnostic inputs/
code/results recorded after primary, no feedback or tuning.

## Research meaning
This is an advance from imitation towards actual goal-directed
construction on finite obligations. Three gains against unchanged
solver, including one new authored task, and cross-family conditional
construction. Yet the general evaluation solver did not gain new
abilities; finite typed design remains a subtask mechanism. G1 not
complete; names do not yet economically transfer beyond fit. Keep
the tested mechanism, not its indiscriminate 3/4 allocation or full
library activation. Don't spend additional versions on variants of
the median or simple sorting tasks. Connect generic failed-obligation
decomposition to mathematical evaluation and require genuine
checked transferable coverage beyond finite design.
