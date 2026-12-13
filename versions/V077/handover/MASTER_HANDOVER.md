# Shape of a Problem · Continue after V77

**For Daniel · 13 December 2026**

V77 is an **exploratory** checkpoint. The frozen V77 experiment proposed in the V76 handover (discovering implications between questions) **has not been run**. Its design is in [V77_DESIGN_NOTE](V77/notes/V77_DESIGN_NOTE.md) and it remains open. Qwen is paused and the human pilot stays with Daniel. Earlier stop rules and negative findings remain in force.

## Research question (unchanged)

When the available operations cannot settle a problem, can the reason for failure specify what to construct next?

## Where the evidence stands after V77

- **Obstruction witnesses name the next language.** On strong powers of odd-cycle complements, a divisibility witness and a forced-element witness ruled out the coset language. Changing only the named property gave orbit languages, which found the known optima 17 and 16. In five dimensions nothing beat 35 and 32.
- **One engine, three families.** Codes, odd-cycle powers and caps in AG(n,3) (3-point constraints, affine symmetry). Nine known optima found from an empty start, including the 112-cap in AG(6,3). These are rediscoveries, not new results.
- **Necessary information does most of the work, and can be made exact.** 77% (θ′ engine) and 59% (k-wise engine) of candidate languages were closed with no search. All 284 numerical closures were re-proved with integer arithmetic, and a standalone checker re-verifies the exported certificates.
- **Symmetry languages stall on symmetry-poor answers.** The open cases' best sets have stabilizers of order 7 and 8.
- **A new witness type, mismatch:** the constraints have a symmetry the problem lacks. On Golomb rulers it led to the quotient Z → Z_M: optimal rulers for 10, 11, 12 and 14 marks, near-optimal otherwise, beating a simple baseline on 15 and 16 marks. As a general routine it took the right decisions on six problems and solved sum-free sets via a scaling-only gap. **It lost badly to direct search on sets without 3-term progressions.**
- **New rule from that loss:** a witness says a move exists, not that it pays. Run the move and direct search at equal cost, and keep the winner.

Full claims and boundaries: [CLAIM_LEDGER](V77/CLAIM_LEDGER.tsv).

## Direction set during V77

Daniel's collaborator asked to **stop over-optimising small cases and focus on generality**. The proposed thesis and the move/witness update are in [MOVES_AND_WITNESSES](V77/MOVES_AND_WITNESSES.md). They are for Daniel to accept, amend or reject.

## Proposed next experiment · V78

**Freeze first.** Write a protocol before seeing any outcome:

- **Problem selection:** two or three problems chosen by someone other than the engine's author, at least one with a non-translation hidden symmetry.
- **Budgets** and **baselines:** direct exact or specialist search, plus the C local search.
- **Success criteria:** decision correctness, solution quality and total cost including failed moves.

**Then run.** For each problem:

1. Run the invariance-gap routine unchanged.
2. Run every move it proposes and direct search, at equal cost.
3. Keep the winner, and record losses in a separate column.
4. Add construct-then-repair for misses (the quotient cut seeds a local repair in the original space).

The frozen implication experiment from the V76 handover can run alongside, or follow, as V79.

## Suggested opening request for a new session

Read START_HERE.md, MASTER_HANDOVER.md, the unchanged guide, the V77 report and claim ledger. Continue Shape of a Problem with a frozen V78 blind test of the invariance-gap routine against direct search, on problems chosen by Daniel. Preserve the baselines, cost accounting, negative results and the open implication experiment. Leave Qwen paused and the human pilot with Daniel. Create a reproducible checkpoint.
