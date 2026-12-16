# Post-primary audit of retained failures (no code changes)
All observations below refer to recorded frozen primary runs. No new solver
tests, tuning, or references leaked into search.
- regression_exposed S5: V194 inherited certified at 296,364 (294,866
  inherited). V195 paid 33,352 before inherited (including 10,116 lower,
  10,100 binder_row, 10,003 closed_scalar); no fibre offers, refinement
  rejected. Only 266,648 remained; unresolved. Cheap applicability must
  precede expensive lowering or be a cancellable jointly scheduled task.
- regression_fresh C3: V194 inherited certified at 109,908; V195 eager
  original expansion hit its cap (65,869 lower, 65,855 binder_row, 64,760
  closed_scalar). Inherited received only 99,576; unresolved.
- v191_fresh 06: V194 certified at 137,713; same failure pattern (66,190
  lower, 66,176 binder_row, 65,481 closed_scalar); inherited received 99,527.
- Fresh 13 permutation: V194 certified in 3,433; V195 generated six fibre
  offers, spent 203,114 (96,500 fibre_coefficient, 85,558 fibre_guard,
  12,423 fibre_row) before inherited solved with exactly the same 2,425
  inherited work. Serial also solves but at 174,723. Admission and resource
  economics, not proof soundness, dominate these losses.
- V188 breadth 16: V194 300,000 unresolved, retained 141,852 and serial
  77,263 certified 3725; policy-free replays cost 66,823 and 66,826.
  Original-only 300,000 unresolved. Serial beats retained; retaining work
  is implemented but current priority heuristic is not superior.
- V194 fresh 12 and V195 fresh 09 disjunction: unresolved in all four
  arms. No sound disjunctive pruning rule was added; do not conflate
  intersection with union. The negative cases remain in archive.
