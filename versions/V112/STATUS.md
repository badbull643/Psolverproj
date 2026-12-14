# V112 · information levels of operations; counting by parts; multiplicative conjectures (not frozen)

**14 December 2026 · Claude.** This version follows Daniel's observations:
- the elementary operations need no information about the objects (what does an exhaustive list look like, and can
  it be proved?);
- K1's decomposition should come from a general partition operation.

## 1 · Information levels (`INFORMATION_LEVELS.md`, `psolve/infolevels.py`)
- **The levels:** natural (commutes with every function) < equality (commutes with every bijection) < order <
  specific values.
- **The references, checked in this session:**
  - level 1 is complete by the container representation theorem (Abbott, Altenkirch, Ghani);
  - level 2 is complete relative to first-order logic (Chandra and Harel's generic queries, Codd's relational algebra);
  - with fixed points and counting, a complete list of the efficient operations is an open problem (Immerman–Vardi
    holds only on ordered structures; Cai–Fürer–Immerman; Gurevich's conjecture).
- **The engine's own check:**
  - it classified every verb;
  - it counted all renaming-invariant maps A^m → A^k (orbit–stabiliser counts, cross-checked by brute force);
  - it found that level 2 is all of them exactly from n ≥ m + 2 on.
- **Use:** named ideas are charged their information level in the compression score.

## 2 · Counting by parts (`psolve/partition.py`)
- **For counts over subsets whose condition is a conjunction of local constraints:**
  - the interaction is read off the condition term (which elements each constraint can see);
  - constraints are evaluated three-valued on partial choices (counts become intervals);
  - the undecided elements are partitioned by shared open constraints, repeated to closure (`group` + `repeat`);
  - components are counted separately and remembered, and the search branches on the first open constraint.
- **The product rule is not assumed.** It is checked against brute force on small sizes, then named as a law.
- **K1:** exact counts at sizes 1–6 (1, 3, 81, 525, 354375, 4501875), where listing stopped at size 3. Size 7 takes more
  than 540 s.

## 3 · The factor verb, and multiplicative conjectures
- **Factor:** for any integer sequence that nothing else describes, the values are factored, and each prime's
  exponent sequence is described by the verb relations.
- **Multiplicative conjecture:**
  - positions are grouped by local type (their 3×3 neighbourhood);
  - each prime's exponent is fitted exactly as a sum over a few types;
  - a fit is accepted only if it is unique and the informative sizes (those where the chosen types occur) outnumber
    the unknowns by two.
- **What the evidence standard did:**
  - a weaker standard (one check) predicted the right K1 answer, 3^4 · 5^16 · 7^16, from sizes 1–6, but a *wrong*
    answer from sizes 1–5;
  - the standard was therefore tightened twice. Under it, K1 needs size 7, which counting by parts cannot reach in the
    budget, so the engine now gives no answer rather than a wrong one.
- **Disclosure:** local types were added after the K1 answer was known, so K1 is development, not held-out.

## 4 · Scheduler fixes
- A direct evaluation over more objects than any rate can list is finished at once.
- When no task is predicted to pay, the rest of the time goes to discovery, instead of trying tasks at random.
- The plan's horizon covers all of the remaining time; it covered 60 % before, which hid size 7 from the planner.

## Test (20 problems at 60 s, plus K1 at 600 s)
- **19/20 at 60 s.** K1 is missed with no answer (previously, in one run, it was wrong under the weak standard).
- **K1 at 600 s:** exact counts to size 6; no answer under the strict standard.

## Not done
- **A faster counter.** A frontier-based transfer matrix would reach size 7 and beyond; it is the clear next step for K1.
- **Resumable counting blocks:** counting restarts a size when it gets a new block.
- **Partition candidates beyond the interaction graph** and local types (residues, orbits): designed, not built.
