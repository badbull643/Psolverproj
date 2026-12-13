# Shape of a Problem · V77 report

13 December 2026 · Exploratory checkpoint after V76 · Prepared for Daniel

## What V77 is, and is not

V76's handover proposed a **frozen** V77 experiment on discovering implications between questions. **That experiment has not been run.** Only its design work is here ([V77_DESIGN_NOTE](notes/V77_DESIGN_NOTE.md): Helly-bounded implication certificates, controls and the rounding rung). It remains the open protocol.

What V77 records instead is an **exploratory** line developed with Daniel's collaborator. It starts from ideas in the tensor-geometry papers and follows the programme's core question: *when the available operations cannot settle a problem, can the reason for failure specify what to construct next?* Midway the collaborator set a direction: **stop over-optimising small cases and focus on generality**. Nothing here was frozen in advance, and all of it should be read as hypothesis-generating.

## The thesis as it now stands

> Understand a problem by comparing the symmetries of its parts. Witnesses come in two kinds: **obstructions** (what a language cannot reach) and **mismatches** (a symmetry the constraints have but the problem lacks). Each witness names the next move. Every move must still beat direct search on cost.

## The sequence of findings

| Step | Note | Finding |
|---|---|---|
| 1 | [Tensor ideas](notes/TENSOR_IDEAS_NOTE.md) | Nine transferable patterns from the tensor-geometry papers. The coset task on strong powers of odd-cycle complements was set up as a test bed. |
| 2 | [Escalation](notes/ESCALATION_NOTE.md) | **Obstruction witnesses work.** The coset language is provably capped at 14 for C̄₇⁴ (sizes are multiples of 7; the Lovász ceiling is 19) and empty for C̄₉ (a forced element 3g). "Break only what the witness names" led to orbit languages, which found the known optima 17 and 16. Five dimensions: no improvement on 35 and 32. Lesson: keep the incumbent. |
| 3 | [Generality, round 1](notes/GENERALITY_NOTE.md) | **One engine, two families** (codes, odd-cycle powers). Known optima found in all seven known cases from an empty start. Proved per-language ceilings (weighted θ′) closed 77% of 1,974 languages with no search. The open cases have tiny stabilizers (7 and 8): symmetry languages stall exactly where the best answer is symmetry-poor. |
| 4 | [Generality, round 2](notes/GENERALITY_NOTE.md) | **A third family outside the class:** caps in AG(n,3), with 3-point constraints and affine symmetries. Optima 20, 45 and 112 found (112 in 9.7 s). **Exact certificates:** all 284 numerical closures were re-proved with integer arithmetic, and a standalone checker re-verifies the exported certificates. |
| 5 | [Golomb rulers](notes/GOLOMB_NOTE.md) | **The real test.** A problem with 2 symmetries. A *mismatch* witness (the constraint is translation- and scaling-invariant, the interval is not) led to the quotient Z → Z_M. Optimal rulers for 10, 11, 12 and 14 marks; within 1 to 5 of optimal for 8, 9, 13, 15 and 16. Plain search, *told the length*, found nothing for 15 and 16 marks in 240 s. |
| 6 | [Invariance gap](notes/INVARIANCE_GAP_NOTE.md) | **The mismatch test as a general routine.** It reproduces the Golomb decision, finds no gap on the three symmetric families, and on sum-free sets finds a *scaling-only* gap and derives a different cut-back (preimage), giving the optimum at once. **Negative:** on sets without 3-term progressions the move is available but loses badly to direct exact search. |

## What the evidence supports, and what it does not

**Supported, within these tests:**

- Obstruction witnesses can be computed cheaply and name a specific next language.
- Necessary information does most of the work when the languages are symmetric: 77% (θ′ engine) and 59% (k-wise engine) of languages were closed without search.
- Language closures can be made exactly checkable.
- Mismatch witnesses identify a different kind of move (a quotient). That move paid off for Golomb rulers and sum-free sets.

**Not supported, or open:**

- **No new mathematics.** Every optimum found was already known. The certificates close languages, not the problems.
- **Not blind.** I wrote the escalation rules after seeing their motivating cases, and I chose the test problems.
- **Moves do not always pay.** On progression-free sets the escalated move lost to direct search. Mismatch says a move exists, not that it is worth taking.
- **Baselines are deliberately simple** (C local search, plain DFS). Specialist solvers are much stronger.
- **The five-dimensional odd-cycle cases** (35 and 32) were not improved by any method.

## Cost accounting (summary)

All runs used one or two cloud cores. Time caps are stated per experiment in each note. Searches stop at caps, so results can depend on machine speed. Where a method was given information (a seed set, a target length), the note says so. Verification time is excluded from method times. Full per-run figures are in `outputs/` and the notes.

## Moves and witnesses

The elementary-move list and the witness types are updated in [MOVES_AND_WITNESSES.md](MOVES_AND_WITNESSES.md). The update proposes **quotient** as a named move, or as the recognised combination *group + cancel*.

## Next

1. **A blind test under a frozen protocol.** Someone other than the engine's author picks two or three problems. Freeze budgets, baselines and success criteria before running. Run both the escalated move and direct search, and keep the winner.
2. **Construct then repair:** use the quotient cut as a seed for local repair in the original space, for the Golomb orders it missed.
3. **The frozen V77 implication experiment** from the V76 handover remains open. The Helly-certificate design note is ready for it.
