# V104 · development log (track S, development suite only; nothing frozen)

**14 December 2026 · Claude.** Charter goals: G1 (one general core). All runs are solver-only (track S) on Claude's literal encodings of the development suite. These are development results: they are never claims (charter §5).

## What was built

All of it is Claude's design work between runs, not discovery by the engine (charter §2).

- **One problem format.** A Python file:
  - `PARAMS` holds every constant in the statement;
  - `KIND` is one of count, max, min, exists, all, sum or value;
  - `OBJECTS` is built only from typed constructors;
  - `ok` and `score` copy the condition and the quantity as stated.
- **Time-capped evaluation.** Calls into an encoding run in worker processes that work on both Windows and Linux. There is also a hard per-problem watchdog in the runner and in the harness.
- **Small cases.** Each constant is varied, with the others at their stated values or small. Invalid values are skipped, not counted as time-outs. This fixes the two BMO1 faults.
- **Describe.** Polynomials, linear recurrences, quasi-polynomials, hypergeometric terms and yes/no predicates. Every family either fits and is checked on terms it was not fitted to, or returns an exact certificate that it cannot fit.
- **Build on failure.** When no family fits:
  - the certificates and a witness (growth, alternation) form an obligation;
  - constructions from the verb grammar (compare, collect, restrict, transform, combine, reverse; depth 2) are tried in the order the witness suggests;
  - a construction is accepted only if it predicts terms hidden from the whole build step.
- **Full size, cooperative.**
  1. A quick local search supplies a valid set.
  2. Probing small sets supplies the minimal forbidden configurations; it is complete up to size 4.
  3. Counterexample-guided learning: a candidate that fails the condition is shrunk, or grown, by divide and conquer (QuickXplain) to minimal failing pieces, which become constraints. When no set better than the incumbent satisfies them, the incumbent is optimal. This assumes the monotonicity that was checked on samples, with decisive checks on the empty set and the full set.
  4. Local search for whatever time is left.
- **Evidence report.** Plain text listing what was computed, described, built, learned and proved, with the evidence strength of the chosen answer:
  - exhaustive;
  - exact-structure;
  - pattern;
  - search;
  - partial.

## Development runs (31 problems, 90 s each unless stated)

| Run | Correct | Notes |
|---|---|---|
| r1 (60 s, stopped at O02) | 11 of 12 | hung on O02: calls into the encoding in the main process had no time cap |
| r2 (90 s, stopped at O02) | 10 of 12 | constraint learning starved local search (C01, C04 lost) |
| **r3** | **25 of 31** | cooperative full-size stage and watchdog |
| after r3, two fixes (checked individually) | O20, C07 now right | integer printing limit lifted; probing to size 4 again |

**Misses still open after the fixes (4 of 31):**
- **C02 (Golomb ruler) and O14 (real numbers):** outside the format, as declared in the encodings.
- **O02 (EGMO board):** the literal encoding is too slow beyond 3 x 3 boards, so there are only 3 small cases (1, 1, 4) and no description.
- **O06 (pairs with no digit 0, summing to 1000):** the count over unbounded pairs stops before the search reaches a + b = 1000. Its partial count (128) is wrong. The report now says plainly that a partial count is an answer only if nothing lies beyond the searched range.

**Proved exactly by the engine's own constraint learning:**
- O15 (67) and O16 (23);
- C05 (29), C07 (7), C08 (92 solutions) and C09 (5).

**Right by pattern:**
- O01, O04, O05, O10 and O13, all from small cases;
- O17, from small cases even though direct evaluation was too slow.

## NOT IMPLEMENTED (complete list at this point)

1. **Deriving bounds from the condition.** O06 needs "a + b = 1000 forces both below 1000". This needs reading equalities and inequalities in the condition (for example from its syntax tree) or another general way to bound unbounded searches.
2. **Real numbers, and sets drawn from unbounded integers.** There are no constructors for them (O14, C02).
3. **Two-parameter descriptions.** Constants are varied one at a time, or with the others small. There is no joint table of two constants.
4. **Symmetry.** No automatic symmetry detection or orbit search in V104 yet. The V86–V89 work is not ported.
5. **Payoff-based time sharing.** The stage order and time shares are fixed rules (V94's adaptive sharing is not ported).
6. **The library across problems.** Built sequences are stored and offered for subtraction, but no other reuse is implemented or measured.
7. **Naming by a defining relation (V103).** Not ported.
8. **Proofs.** Answers come with evidence strengths, not proofs. The exact-structure proofs assume monotonicity, which is checked on samples only.
9. **Upward-closed conditions without size as the score,** and counting under upward-closed conditions: only local search.
10. **The Qwen harness** has been tested only in dry-run mode here. Arms A and B have not run on Daniel's machine.
11. **Nothing is frozen.** The held-out protocol (rolling, one problem at a time) has not started.
12. **The development encodings were written by Claude,** who knows the answers, which is acceptable for development only.
