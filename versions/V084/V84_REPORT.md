# V84 · Exact small values for corner-free sets

**13 December 2026 · first attempt at a genuine contribution**

## Question

What is the largest subset of the n × n grid with no corner {(x, y), (x + d, y), (x, y + d)}? Two definitions are in use:

- **d > 0:** only "upright" corners are forbidden. Ajtai–Szemerédi and Kim (2022) use this one.
- **d ≠ 0:** reflected corners are forbidden too. Linial–Shraibman and most recent work use this one.

Asymptotic bounds are well studied. We found no published table of exact values for small n in either definition.

## Results

| n | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **d > 0** | 1 | 3 | 7 | 11 | 17 | 22 | 29 | 37 | 45 | 53 | 63 | ≥ 73 |
| **d ≠ 0** | 1 | 3 | 6 | 10 | 14 | 20 | 25 | 32 | 39 | 48 | ≥ 52 | |

- **How the values were proved:**
  - n ≤ 4: brute force, branch-and-bound, and integer programming.
  - n = 5–8: both a C branch-and-bound and an exact integer program (HiGHS, gap 0), which agree.
  - n = 9–11 (d > 0) and n = 9–10 (d ≠ 0): the integer program only.
- **A set of the stated size is saved for every entry.** `replay.py` checks each one with plain Python.
- **The bounds marked ≥ are not proved optimal.**
  - n = 12, d > 0: the solver reached its time limit at 73.
  - n = 11, d ≠ 0: the solver found 56 but reached its time limit. That set was not saved, so only 52 is witnessed.

The `results/witnesses.txt` file has one line per set. A cell index i means the point (i div n, i mod n).

## How much to trust this

- **Lower bounds are certain.** Each is a saved set that a 30-line checker confirms.
- **Upper bounds for n ≤ 8 rest on two independent methods that agree.**
- **For n = 9–11 they rest on one solver.** HiGHS uses floating point and gives no proof certificate. A second exact method, such as our branch-and-bound run to completion or a SAT solver, should confirm these before anyone cites them.

## Literature status

- **Searches turned up no small-value table.** We searched the web for corner-free exact values and for both sequences; neither matched.
- **One near miss:** the d ≠ 0 values agree with OEIS A244360 for n = 1–7, but that is an unrelated toothpick sequence and differs at n = 8 (33 against 32).
- **OEIS itself could not be queried from here.** Its search page refuses automated access.
- **Two related tables are for different problems:** Christandl et al. tabulate corner-free sets in F₂ⁿ, and Gasarch et al. tabulate 3-AP-free sets of integers.
- **Daniel should search OEIS directly** for 1, 3, 7, 11, 17, 22, 29, 37, 45, 53, 63 and for 1, 3, 6, 10, 14, 20, 25, 32, 39, 48. Only then can we call this new.

## What this says about the engine

The V79a engine reached 43 at n = 9 (d > 0). The true optimum is 45. On this problem, exact methods beat the engine already at n = 9.

## Files

- `code/corner_exact.c`: branch-and-bound. `gcc -O3 corner_exact.c -o corner_exact; ./corner_exact n mode lower_bound seconds`
- `code/corner_ilp.py`: the integer program (scipy ≥ 1.9). `corner_ilp_witness.py` also prints the set.
- `code/check_corner_sets.py`: a standard-library checker.
- `results/witnesses.txt` and `results/solver_log.txt`: the saved sets, and the solver's value lines.
- `python replay.py` checks the sets and the table. `python replay.py --exact` also re-proves n ≤ 8 (needs scipy, about 10 s).

## Next

1. Daniel runs the OEIS lookup.
2. If the sequences are absent, confirm n = 9–11 with a second exact method. Then consider submitting both to OEIS, with the definition stated explicitly.
