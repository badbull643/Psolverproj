# V108 · fair search of nested unbounded quantifiers (not frozen)

**14 December 2026 · Claude.** This version fixes what held-out S1 exposed. Inside a count or minimum, an unbounded
"there exists" or "for all" was searched depth-first, so one case with no witness froze the whole evaluation.

## What was added (`psolve/unbsearch.py`, `evaluate.py`, `terms.py`)
1. **Dovetailing.** Every outer case whose inner search is still open gets a budget of steps per round. The budget
   doubles each round, more outer cases join when the outer domain is unbounded, and budgeted searches resume where
   they stopped. Decided cases are certain; open ones are reported as open. A minimum is final only when every smaller
   case is decided.
2. **A branch closes for certain when the condition implies a limit**, given the values of the outer variables:
   - interval reasoning (V106), which now also reads the outer variables;
   - **divisibility:** `X % M == 0` implies X = 0 or M² ≤ X², and with X and M polynomials in the search variable,
     a root bound (Fujiwara) limits it. This is exact.
3. **Stop rule (checked on samples):** for a conjunct T(x) == C, the search stops once T(x) > C, if T has not
   decreased on any of the values seen so far (at least 64). The evidence is then labelled exact-structure, with the
   assumption stated.

## Test (the 10 problems plus H1 and H2; these two are development problems now, since they were seen)
- **11/12 at 60 s.** H2: 35, exhaustive, in 1.4 s. The other 10 are unchanged.
- **H1 at 60 s:** the partial count was 2. The evaluation needs about 28 s, and direct evaluation gets only 20% of the
  budget, which is 12 s.
- **H1 at 200 s:** 64, correct. The evidence is exact-structure, resting on the sample-checked stop rule.

## Notes
- H1 and H2 now count as development. The next held-out test needs fresh problems.
- The full 31-problem suite was not rerun.
