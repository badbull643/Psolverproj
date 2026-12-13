# V92 · One engine, everything in it: a negative result, honestly recorded

**13 December 2026 · direction from the collaborator:**
- combine the engines;
- leave nothing on the table;
- stop choosing the list of operations ourselves;
- build the strongest engine we can.

## What was built (`code/engine_v92.py`; frozen before evaluation)

- **One loop for both problem kinds.**
- **Operations are generated, not listed.** Every well-typed composition START → RESTRICT → SOLVE → POST of primitive verbs from the V26 grammar becomes an operation: 15 operation families for subset problems, 6 for continuous problems. The primitive verbs are still ours; which compositions exist is generated.
- **Everything included:**
  - **symmetry families:** all three selection rules (V86, V87, V89);
  - **label residue classes** (residues of linear forms mod M), which is the quotient move in general form;
  - **exact solving**, with CP-SAT as one primitive;
  - **neighbourhood search around the incumbent,** freeing whole classes or random elements;
  - **recombination** of the two best answers;
  - **local repair;**
  - **completed exact solves as certificates** that close every coarser family (V81–V83);
  - **failure witnesses with escalation** (V91);
  - **gain per second as the fallback;**
  - **a separate random stream per operation** (V81);
  - **on the continuous side:** cut-and-splice recombination, grow, and saddle breaking.

## Results

**Combinatorial, 25 s each:**

| problem | V92 | V89 engine | CP-SAT alone | known |
|---|---|---|---|---|
| square-free 12 | 83 | 82 | **84** | — |
| cap set F₃⁵ | 40 | 38 | **45** | 45 |
| binary code 10,3 | 64 | 64 | **71** | 72 |
| tiles, 3-AP-free, timetable | 16, 30, 40 | same | same | — |
| Sidon 100 | 12 | 11 | 12 | — |
| random graph, hypergraph | 43, 47 | 33, 43 | 43, 47 | — |
| rectangle-free 10, 13 | 34, 52 | 33, 52 | 34, 52 | 34, 52 |
| x + y = 3z, N = 150 | 75 | (not run) | 75 | — |

- **V92 beat or tied V89 everywhere.**
- **It never beat CP-SAT alone,** and lost to it on 3 problems: square-free (83 against 84), cap set (40 against 45) and code (64 against 71).
- **In 10 of 12 problems the final best came from a CP-SAT call** (in tiles and timetable from the plain search, which hit the optimum straight away). The structural operations rarely produced the winner.
- **The one place a structural operation was decisive is x + y = 3z.** Restricting to residue classes mod 2 found 75 (the odd numbers) automatically: the quotient recovered in general form, with no quotient code. CP-SAT alone also reaches 75 at this size, though.

**Lennard-Jones, 5 s each, the same fresh seeds for both engines:**

| | V91 B2 | V92 |
|---|---|---|
| sizes 8–26 solved | **16 of 19** | 13 of 19 |
| LJ 38 (30 s) | not found | not found |

V92 was worse than the simpler V91 engine, and it missed even the easy sizes 10 and 11.

## Why it lost (diagnosis after seeing the results)

1. **The time got fragmented.** CP-SAT was called in chunks of at most a quarter of the budget, restarting its search each time. On cap sets and codes, one uninterrupted CP-SAT run does much better. Interrupting the strongest component throws away its progress.
2. **More operations meant more exploration cost.** "Untried families first" forces every one of 15 families to run at least once. In 25 s that is a large share of the budget, and most of those runs never pay. V79a already saw this effect (moves that fire but never help still cost time); V92 shows it again at larger scale.
3. **On the continuous side, the extra operations crowded out what worked.** Recombination, plus an archive of previous answers to recombine, took time from the escalating repair loop that made V91 B2 strong at 5 s.

**The lesson:** "always available" must not mean "always given time". Operations need to be available for the witnesses to choose. Time should flow to what is working, and the strongest component should be allowed to keep running rather than be restarted.

## What would make it actually the strongest (not run; for the next step)

- **Let the best operation keep running.** Give the strongest operation (CP-SAT, or the repair loop) a running budget that grows while it keeps improving, rather than restarting it in fixed chunks.
- **Use structure as hints to that operation, not as competitors to it.** Pass symmetric and residue-class solutions, sub-block bounds and certificates *into* CP-SAT (as hints and cuts), as V85's block cuts did. V85 and V89 showed this is where structure helped most.
- **Make exploration cost proportional.** Try only a few operation families early, and widen as the budget grows.

## Files

- `code/engine_v92.py` and `code/run_v92.py`, plus the earlier modules they use.
- `results/`: the result rows and every answer.
- `python replay.py` uses the standard library only: it checks every combinatorial answer and recomputes every energy.
