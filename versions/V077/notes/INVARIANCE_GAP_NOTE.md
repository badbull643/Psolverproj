# Shape of a Problem · The invariance-gap routine, and a first test off the design case

13 December 2026 · Research note for Daniel · Follows [GOLOMB_NOTE.md](GOLOMB_NOTE.md) · Exploratory

## What the routine does

`code/invariance_gap.py` takes a problem as a **domain** plus **constraints** and never looks at the problem's name.

- **Constraints.** Integer linear patterns (forbid every *nontrivial* solution of Σ cᵢxᵢ = 0, using Ruzsa's notion of trivial), or relations on differences (codes, odd-cycle powers).
- **Symmetries.** Each candidate map (translation, scaling, negation, reflection, coordinate swap) is tested empirically: on sampled solutions for the constraints, and on sampled points for the domain. New constraint types need no new symmetry code.
- **Output.** The problem's own symmetries, the **constraint-only** symmetries (the gap), the rule chosen and, for the quotient rule, the cut-back type.

**Rules.**

- **R1 · No gap.** The domain already carries the constraint group, so use orbit languages directly.
- **R2 · Gap, interval domain, integer linear constraints.** Pass to the quotient Z → Z_M. The cut-back type is derived, not chosen by hand. When the coefficients sum to a non-zero number, every solution mod M is nontrivial, so the **preimage** of a valid residue set is valid. When they sum to zero, a **window** of N ≤ M consecutive residues is needed, so that distinct integers stay distinct.
- **R3 · Any other gap.** Report it and do nothing.

## Decisions on six problems (`outputs/N_invariance_gap.csv`)

| Problem | Problem's own symmetries | Constraint-only symmetries (gap) | Rule | Cut-back |
|---|---|---|---|---|
| Golomb / Sidon, [0, 50] | reflection | translation, scaling, negation | R2 | window |
| No 3-term progression, [1, 50] | reflection | translation, scaling, negation | R2 | window |
| Sum-free, [1, 50] | none | scaling, negation | R2 | preimage |
| Cap set, AG(4,3) | translation, negation, swap, scaling | none | R1 | – |
| Binary code n = 8, d = 3 | translation, negation, swap | none | R1 | – |
| C̄₇ strong power, d = 4 | translation, negation, swap | none | R1 | – |

- It reproduces the hand-made Golomb decision.
- It correctly finds **no gap** on the three families where orbit languages already worked.
- For sum-free sets the hidden symmetry is **scaling, not translation**: sum-free sets are not translation-invariant (coefficient sum 1). The routine still takes the quotient, but derives a *different* cut-back.

## Execution of R2 on two problems not used to design it (`outputs/N_quotient_execution.csv`)

60 s per instance. Exact references: ⌈N/2⌉ for sum-free sets (classical). For progressions, r₃(N) was computed exactly here (`code/r3_exact.c`, cross-checked by brute force up to N = 26 in `replay.py`).

| Problem | N | Quotient move found | Exact optimum | Source |
|---|---|---|---|---|
| Sum-free | 20, 40, 60, 100, 200 | **10, 20, 30, 50, 100** | 10, 20, 30, 50, 100 | Z₂, residue {1}, preimage (the odd numbers) |
| No 3-term progression | 20 | **9** | 9 | Z₃₅, window |
| No 3-term progression | 30 | **12** | 12 | Z₅₉, window |
| No 3-term progression | 40 | 14 | 15 | Z₆₅ |
| No 3-term progression | 50 | 14 | 16 | Z₆₅ |
| No 3-term progression | 60 | 14 | 19 | Z₆₅ |

**Reading.**

- **Sum-free: a clean success on a non-shift symmetry.** The routine found the scaling-only gap, chose the preimage cut-back *because* the coefficients do not sum to zero, and the first modulus tried (Z₂) gave the optimum: the odd numbers. It is trivial mathematics, but the point is that the decision chain is right on a case it was not built for.
- **3-term progressions: a clear negative.** The move is *available*, and it reached the optimum for N = 20 and 30, but it falls behind from N = 40. Meanwhile plain exact search in the original space computes every r₃(N) for N ≤ 60 in **0.26 s in total**. Two reasons. Large progression-free sets are not windows of small modular constructions with symmetry (the scan never got past M = 65). And the original problem is simply easy for direct search at these sizes.
- **Lesson.** A mismatch witness says a move **exists**, not that it **pays**. The project's cost rule applies: compare with direct search in the original space before preferring the escalated language. The loop should run both and keep whichever wins, the same "keep the incumbent" lesson as ESCALATION_NOTE, now at the level of moves.

## Limits

- I wrote the routine after Golomb, and I chose the test problems. It has not been run blind.
- Symmetry tests are empirical (300 samples per map), so a map could pass by chance on rare constraint types. The sampled maps are a fixed small family.
- R2 is implemented only for interval domains with integer linear constraints. Other gap types stop at R3.
