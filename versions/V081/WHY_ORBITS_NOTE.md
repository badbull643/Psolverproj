# Shape of a Problem · V81: why do orbit languages work? Plus the per-move seed fix

13 December 2026 · Exploratory (not a frozen test) · `code/why_orbits.py`, `results/why_orbits.jsonl`

## The hypothesis (from V80)

Orbit languages paid on 6 of 7 symmetric blind problems. The working explanation had two parts:

- **(a)** at these sizes an optimum is often *symmetric*, that is, it lies in some orbit language;
- **(b)** searching inside an orbit language is far *faster*, because it has about 1/|H| as many variables.

## Test

Eight small instances across four problem families. Each got full branch-and-bound (30 s cap; exact if it completed) and an exhaustive search of every subgroup language of the problem's symmetry group (10 s each).

| Instance | Best value: full search | Best value: any orbit language | Symmetric optimum? | Time to that value: full vs language |
|---|---|---|---|---|
| No-three-in-line 6 | 12 (exact) | 12 | **yes** | 0.07 s vs < 0.01 s |
| No-three-in-line 8 | 15 (capped; optimum 16) | **16** | **yes** | not reached in 30 s vs 0.003 s |
| Rectangle-free 7 | 18 (capped; optimum 21) | **21** | **yes** | not reached vs 0.02 s |
| Rectangle-free 8 | 21 (capped; optimum 24) | **24** | **yes** | not reached vs < 0.01 s |
| Grid Sidon 6 | 9 (exact) | 9 | **yes** | 0.002 s vs < 0.01 s |
| Corner-free 7 | 28 (capped) | **29** | **yes** (exceeds full search) | – vs 0.005 s |
| Corner-free 6 | **22 (exact)** | 21 (exact in its language) | **no** | – |
| Grid Sidon 7 | **11** (capped) | 10 (exact in every language) | **no** | – |

## Reading

- **Both parts of the hypothesis hold where they apply.** In 6 of 8 instances an optimum (or the best value known here) is symmetric, and the language reaches it in milliseconds. In three of those cases, full search could not reach it at all in 30 s.
- **Small subgroups do the work.** The winning languages almost always come from subgroups of order 2 or 4. The full 8-element group is usually too restrictive: for rectangles at n = 8 its language contains nothing useful.
- **The two failures are informative, and they come with a proof.** For corner-free n = 6 and grid Sidon n = 7, the language searches *completed*. That proves no set symmetric under any of these subgroups reaches the optimum. This is exactly the condition under which orbit languages must fail, and the engine can detect it.
- **So the mechanism is:** symmetric optima are common but not universal; a language search is a much smaller search; and when it completes below the target, it certifies that the move is useless here. That turns the empirical rule "orbit languages usually pay" into a rule with a stated condition, and a check for when the condition fails.

## Per-move seeds (fixing the V80 confound)

V80's ablation was noisy because all moves shared one random stream (rectangle-free n = 10: 28 with the quotient, 32 without it, although the quotient gained nothing). `code/v81_engine.py` gives each move its own seeded generator. Rerun, it gives 32 both with and without the quotient, with identical stage gains (`results/seed_check.txt`). **The confound is gone.**

## Limits

- Small sizes chosen by the author, 30 s and 10 s caps, one run each. "Optimum" means exact only where marked. Otherwise it is the literature value (no-three-in-line, rectangles) or the best found here.
- Exploratory: no protocol was frozen for this check.
