# V95 · Stretch problems, part 1: Thomson at large N, and job-shop scheduling

**13 December 2026 · problems chosen by the collaborator:**
- the Thomson problem at large N;
- law discovery;
- job-shop scheduling;
- olympiad problems.

This part covers the first and third. The protocol was frozen before running (`code/run_v95.py`).

## A · Thomson problem, N = 100–200 (45 s each)

Same seeds for both engines. References: best-known energies from the Wikipedia table (which runs to N = 470).

| N | V94 engine (all operations, payoff sharing) | V91 B2 |
|---|---|---|
| 100 | best known | best known |
| 122 | **best known** | +0.13 |
| 150 | best known | best known |
| 200 | +0.071 | **+0.026** |

- **V94 reached the best-known energy on 3 of 4 sizes, B2 on 2.**
- **One run each, so this is not a reliable difference between the engines.** Both scale well to these sizes in 45 s.
- **The largest instance is not solved by either.**

**Deviation, logged:** at large N both engines use a faster estimate of the lowest Hessian eigenvalue (iterative). It crashed at N = 150 when it failed to converge. The fix: non-convergence counts as "no saddle detected", and the run resumed from N = 150. The rows for N = 100 and 122 are from before the fix and are unaffected. This estimate can also miss weak saddles at large N, for both engines alike.

## C · Job-shop scheduling (45 s each)

This is a new problem shape: orderings of operations on machines, rather than sets or points. Instances come from OR-Library; the best-known makespans are from the jsspInstancesAndResults survey.

**The engine's adapter** follows the V93 design:
- **structure phase** (15% of the time): dispatch rules, then exact re-solving of freed machines or time windows around the best schedule;
- **payoff sharing and escalation** among those operations;
- **the classic one-machine lower bound;**
- **one uninterrupted CP-SAT run** with the best schedule as a hint.

| instance | best known | engine | CP-SAT alone | proved optimal? engine / CP-SAT alone |
|---|---|---|---|---|
| ft10 (10 × 10) | 930 | 930 | 930 | no / **yes** |
| la16 (10 × 10) | 945 | 945 | 945 | yes / yes |
| la21 (15 × 10) | 1046 | 1046 | 1046 | no / no |
| abz7 (20 × 15) | 656 | **665** | 672 | no / no |

- **The engine reached the best known on the three easier instances.**
- **On the hard one, abz7, it found a better schedule than CP-SAT alone (665 against 672):** the first time in the project that the engine beat CP-SAT on a value. This is one run each, and CP-SAT's search is randomised, so it needs repetition before it counts as evidence.
- **On proofs the engine was worse:** it failed to prove ft10 optimal in 45 s, which CP-SAT alone did. Its proved bound stayed at the simple one-machine bound (796). A plausible cause is that the hint steers CP-SAT towards improving the schedule rather than raising the bound. This is the mirror image of V93, where structure made the bounds better.

## What this says

- **The unified design transfers to a third problem shape (orderings)** with a short adapter, and stays at the standard solver's level.
- **Feeding a strong solver a good starting answer can help the answer and hurt the proof.** The engine should keep two goals apart: improve the answer, and prove a bound. That might mean running a second, bound-focused CP-SAT run when proof matters.

## Files

- `code/run_v95.py`, plus the V94 modules.
- `data/jobshop1.txt`: OR-Library.
- `results/`: the result rows, Thomson configurations and job-shop schedules.
- `python replay.py` uses the standard library only: it recomputes every energy and re-checks every schedule against the data.
