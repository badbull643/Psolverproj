# V88 · Why symmetry stops short, and what would close the gap

**13 December 2026 · direction set by the collaborator: beating solvers on time was never the point. Study why symmetry gets close but not all the way, and what further operations reach the optimum.**

## Method (exact, so search luck plays no part)

For each instance, using the same symmetry families the engine finds automatically (V87 rule), integer programs compute:

- **OPT:** the true optimum.
- **SYM:** the best answer that is symmetric under some family, solved exactly within each family.
- **DIST:** the fewest changes (removals plus additions) that turn the best symmetric answer into an answer of size OPT.

Part A covers small instances, where OPT can be proved. Part B covers the larger sizes where the engine fell short, measured against known values.

## Part A · small instances (`results/v88.jsonl`)

**In all 21 instances where the optimum was proved, an automatically found symmetric family already contains an optimal answer.** The gap is 0 and the distance is 0 in every one:

- corner-free, d > 0, n = 5–9;
- corner-free, d ≠ 0, n = 5–8;
- square-free, n = 5–8;
- no-three-in-line, n = 5–8;
- rectangle-free, n = 5–7;
- cap set in F₃³.

Four instances were not proved within 60 s:

| instance | best symmetric | target | note |
|---|---|---|---|
| no-three-in-line 9 | 18 | 18 (= 2n, known) | symmetric reaches it; the solver alone only found 17 |
| cap set F₃⁴ | 20 | 20 (known) | symmetric reaches it |
| **rectangle-free 8** | 21 | 24 (known) | every sampled family proved ≤ 21. A 24 is just **1 removal + 4 additions** away (proved minimal). |
| **square-free 9** | 49 | ≥ 50 (found, not proved optimal) | **every** family (all 1- and 2-generated subgroups of the 8 symmetries) proved ≤ 49. The 50 found is ≤ 23 changes away (not proved minimal). |

## Part B · the larger sizes where the engine stopped short (`results/v88_large.jsonl`)

At most 15 s per family. Most families were not solved to proof, so these symmetric values are lower bounds.

| instance | engine | exact symmetric search | reference |
|---|---|---|---|
| corner-free d > 0, n = 10 | (not run) | **53** | 53 (V84) |
| corner-free d > 0, n = 11 | (not run) | **63** | 63 (V84) |
| no-three-in-line 12 | 22 | **24** | 24 |
| square-free 12 | 80 | 83 | 84 (CP-SAT, unproved) |
| rectangle-free 10 | 27 | 30 | 34 |
| rectangle-free 13 | 36 | 43 | 52 |
| cap set F₃⁵ | 42 | 40 | 45 |
| binary code n=10 d=3 | 64 | 40 | 72 |

**One illustration (hand-picked, labelled as such):** for rectangle-free 13, search restricted to the single symmetry "shift rows and columns together, (x, y) → (x+1, y+1) mod 13" reaches **52 in about 1 s**. That is the known optimum, the projective plane of order 3. The engine had found this symmetry inside its group (it checks out as a symmetry), but never sampled it.

## The answer to the question

**Why did symmetry not go the whole way? Three different reasons, each needing a different extra operation:**

1. **Mostly, symmetry was not the limit; the search inside the family was.** At every proved size, and at corner-free 10–11 and no-three-in-line 12, the optimum is symmetric. The engine fell short (for example 43 against 45 at corner-free 9, and 22 against 24 at no-three-in-line 12) because its search within the family is a time-limited heuristic.
   - **Missing operation:** solve the symmetry-reduced problem exactly. Composing "restrict to a family" with "solve exactly" closed every one of these gaps.
2. **In huge symmetry groups, the limit is choosing the symmetry.** Rectangle-free grids, cap sets and codes have groups of 10¹⁰–10²⁰ elements. Their best structures are known to be highly symmetric, but under special subgroups that random sampling essentially never hits. The rectangle-free 13 illustration shows the right subgroup reaching the optimum instantly.
   - **Missing operation:** principled subgroup selection. One candidate: prefer symmetries that move every element with orbits of equal size, like the cyclic shift. A second candidate: enumerate symmetries type by type (one representative of each conjugacy class) instead of sampling.
3. **Sometimes symmetry genuinely cannot reach the optimum.** Square-free 9 is the one clear case: every one of its symmetric families is proved ≤ 49, yet 50 exists. The 50 found is not a small repair of the symmetric 49 (up to 23 changes). Rectangle-free 8 may be a milder case: its 24 is 5 changes from the best symmetric 21. It may also simply be reason 2, a subgroup we didn't sample.
   - **Missing operations:** symmetry-breaking moves.
     - **Small defects:** an exact local search of radius about 5 around the symmetric answer (our repair only changes up to 3 elements at a time).
     - **Square-free 9:** something else, for example symmetry on only part of the grid. This is the open case worth studying next.

## Deviations, logged

- **The 15 s cap per family in part B did not take effect at first.** A default argument fixed 60 s when the function was defined, so rectangle-free 10 used up to 60 s per family. It was fixed and the remaining four instances rerun with 15 s. Rectangle-free 10's row is from the 60 s version.
- **The part B file wrongly recorded an engine value (43) for corner-free n = 10.** The 43 was n = 9 (V83); the engine was never run at n = 10. The table above corrects it, and the raw row is left as written.
- **Part A instances with an unproved optimum** (60 s limit) have no distance computed. Their two most informative cases were analysed separately (`results/v88_exceptions.jsonl`, 120 s limit).

## Next, if wanted

1. **Make "restrict to a symmetric family, then solve exactly" an engine move,** and measure it across the V87 problems.
2. **Subgroup selection in huge groups:** test equal-orbit cyclic symmetries and conjugacy-class representatives on rectangle-free grids, cap sets and codes, with no hand-picking.
3. **Square-free 9:** prove the optimum, then examine how far from symmetric the optimal answers are (do they have partial symmetry?). This is the cleanest example of where symmetry genuinely stops.

## Files

- `code/gap_anatomy.py`: part A.
- `code/gap_anatomy_large.py`: part B.
- `results/`: the rows and all saved sets.
- `python replay.py` uses the standard library only, and rechecks every saved set and the counts above.
