# V87 · A mixed benchmark against a standard solver

**13 December 2026 · the fair test we had not yet run**

## Question

On problems we did not choose to suit it, does the engine beat a standard off-the-shelf solver? And does symmetry still drive its gains once the problems aren't all grids?

## Protocol (frozen before any run; code in `code/run_v87.py`)

- **Nine problems in the V86 format,** in three groups:
  - **symmetric:** square-free grid 12 × 12, cap set in F₃⁵, binary code (length 10, distance 3), 2 × 3 tiles on a 10 × 10 board;
  - **little or no symmetry:**
    - 3-AP-free subset of 1..120;
    - Sidon set in 1..100;
    - independent set in a random graph (200 points);
    - random hypergraph (120 points, 1,200 forbidden triples);
  - **outside pure combinatorics:** an exam timetable (40 courses, 8 slots, random clashes) and the tile packing.
- **Three methods, 25 s each:**
  - the engine (V86, adopting its all-subgroups fix, with its stages now sharing the full 25 s);
  - CP-SAT (2 workers);
  - plain local search.

## Results

| problem | engine | CP-SAT (proved bound) | local search | engine stage gains |
|---|---|---|---|---|
| square-free grid | 80 | **84** (144) | 78 | symmetry +9 |
| cap set F₃⁵ | 42 | **45** (243) | 38 | symmetry +4 |
| binary code n=10, d=3 | 64 | **71** (91) | 58 | none |
| 2×3 tiles on 10×10 | 16 | 16 (optimal) | 14 | none |
| 3-AP-free in 1..120 | 30 | 30 (120) | 25 | none |
| Sidon set in 1..100 | 11 | **12** (100) | 11 | none |
| random graph | 33 | **43** (61) | 37 | repair +4 |
| random hypergraph | 43 | **47** (120) | 39 | repair +2 |
| exam timetable | 40 | 40 (optimal) | 40 | none |

All 27 answers are valid. Known optima for comparison: the largest cap set in F₃⁵ has 45 points, and the largest binary code with these parameters has 72 words.

## What it shows

1. **The engine never beat CP-SAT.** It lost on 6 problems and tied on 3, and two of the ties are easy instances that CP-SAT solved to proven optimality. CP-SAT reached the known optimum for cap sets (45). As a standalone solver at these sizes, the engine is not competitive with standard tools.
2. **Symmetry helps only where there is symmetry, and in only 2 of the 4 symmetric problems:**
   - **It helped** on the square-free grid (+9) and the cap set (+4, even from a huge group).
   - **It gave nothing on the binary code,** whose group is also huge, but the sampled subgroups were useless (the V86 problem again).
   - **It gave nothing at all** on the low-symmetry problems.

   So the impression that symmetry is the main operation did come largely from our choice of problems.
3. **The engine is weakest where there is no structure.** On the random graph it scored 33, below even plain local search (37), and CP-SAT got 43. Its depth-first search is a poor starting point there, and nothing structural is available to make up the gap.
4. **The engine beats the plain local search on 6 of 9,** but that baseline is weak.

## Deviations, logged

- **A reporting bug crashed the first launch before any result was written** (a duplicate key name). It was fixed and the run restarted, with no change to any method.
- **The frozen local-search baseline was broken:** it called the repair routine on an empty start, which returns at once (value 0 everywhere). The corrected version starts from one random greedy fill, then runs the same repair. It is reported above and in `results/v87_local_fix.jsonl`.
- **The corrected baseline stops at its first dead end (under 1 s),** so it is a weak reference, not a 25-second local search.

## What this means

- **The engine's value cannot be as a replacement solver.** At these sizes, a standard solver is simply better.
- **The engine's ideas may still be valuable as additions to such solvers.** Two examples:
  - V85 already showed this once: the sub-square cuts turned CP-SAT from failing at n = 8 into proving n = 9.
  - The natural test is symmetry-restricted CP-SAT: tell CP-SAT to search only within a symmetric family (an orbit language) and see whether it finds better answers faster.
- **This changes the question** from "can our engine beat solvers?" (no) to "can our structural operations make standard solvers better?". That is a smaller claim, but testable, and more likely to generalise, including outside combinatorics.

## Files

- `code/run_v87.py`: the frozen benchmark.
- `code/run_v87_local_fix.py`: the logged correction.
- `results/`: the result rows, and all 27 answers as JSON.
- `python replay.py` uses the standard library only.
