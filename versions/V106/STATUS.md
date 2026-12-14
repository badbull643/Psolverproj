# V106 · work in progress (not frozen)

**14 December 2026 · Claude.** This version takes on V105's four development misses. Daniel's clarification: the
built-in list is not an absolute. A built-in item is fine when a problem really needs it, as long as it is declared.

## What was added
1. **Bound propagation** (`psolve/narrow.py`). Interval reasoning on the condition term: forward through
   + − × and backward through `=`, `<=` and `<` in the top-level conjuncts. When this bounds every unbounded integer
   unknown, the domain is replaced by the finite one it implies. This is exact, because every removed object violates
   a conjunct.
   - O06: 1..999 × 1..999, answer 738, exhaustive.
   - O18: was partial, now exhaustive.
2. **Ordering by score** (`terms.py`, code generation). An inner maximum or minimum whose domain and score do not
   depend on outer variables visits objects best-score-first and stops at the first that satisfies its condition.
   This is exact. O02's size-4 case went from a timeout to 0.7 s.
3. **Symmetry read off the problem.** Translation invariance of condition and score, checked on samples, fixes the
   smallest element at 0. Dihedral symmetry of boards is not built yet.
4. **Pruned search over unbounded objects** (`psolve/unbounded.py`). A new domain holds finite sets of unbounded
   integers, listed level by level. The search builds sets element by element and cuts a branch as soon as the partial
   set fails, which is valid when the condition is closed under subsets (checked on samples). The search stops at the
   first valid level when the score is at least the level (checked on samples).
   - C02 (Golomb ruler): 34 in about 20 s, from 41,815 search nodes.
5. **Real numbers and polynomial algebra.** A `reals(lo, hi)` domain is supported in the following steps:
   - bound propagation over real boxes;
   - an exact optimum on rational grids of mesh 1/d;
   - a certificate: eliminate linear equalities, then test exactly whether the gap is a positive semidefinite quadratic
     form (a sum of squares).

   O14: 3 on every grid, proved by the certificate. The certificate covers gaps of degree at most 2 only.

## Short test (60 s per problem, only the problems the changes can reach)
- Result: 9/10.
  - Now right: C02, O06 and O14, which V105 missed, and O18, which is now exhaustive.
  - Unchanged and right: C10, O07, O11, O15 and O16.
- **O02 is still missed.** The small cases are now 1, 1, 4, 4 (size 4 used to time out), but size 5 means 2^25
  colourings, which no listing can reach. This one needs an idea, not speed.
- **The full suite has not been rerun.** The changes are confined to unbounded domains, real numbers, and inner max/min
  over fixed domains.

## From the notes (`versions/V104/DEV_LOG.md`, NOT IMPLEMENTED)
- Items now done: #1 bounds from the condition, #2 real numbers and sets of unbounded integers, #5 payoff-based time
  sharing (V105), #6 the library across problems (V105), and #7 naming by a defining relation (V105, for sequences).
- Item #4, symmetry: translation only. Board symmetries are still to do; they would help O02 only by a factor of 8.
- **Still open:**
  - #3, two-parameter descriptions: a joint table of two constants.
  - #8, proofs: the three sample-checked assumptions in item 4 are labelled as such.
  - #9, upward-closed conditions without size as the score.
