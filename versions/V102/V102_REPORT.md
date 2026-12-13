# V102 · Three fixes to V101: sign-preserving factor, generated names, query budget

**13 December 2026** · Frozen before the fresh run (`code/laws_v102.py`; hash and all development fixes in `code/FROZEN_SHA256.txt`).

## What was done

| V101 defect (items from its list) | V102 |
|---|---|
| (1) The grammar's \|1 + k·u^p\| flipped sign past a pole and caused both wrong laws | **The factor now keeps its sign** everywhere: level 1, naming, bridges and the library. **Development fix (a):** inversion runs only along the monotone branch connected to the data (the return obligation), and the engine abstains on query inputs beyond it, because log\|w\| bridges also jumped across poles. |
| (6) The naming vocabulary was a fixed pool | **Names grow by the same verbs.** When the pool fails, pairs of one-factor maps are combined (product, ratio, sum), optionally under log. |
| (9) No query budget | **60,000 oracle queries per law** |

**Other development fixes,** all on exposed laws only:
- (c) and (e): generated names, and names containing the sign-preserving factor, also start from the grammar's simple values (±1). The sign jump had blocked the optimiser.
- (b): a scan limit was added and then **withdrawn**, because it caused a regression on velocity addition.

## Results

### The two V101 wrong laws (development, exposed)

| Law | V101 | V102 |
|---|---|---|
| II_11_27 | wrong law | **recovered exactly** (merge, then a generated name with the sign-preserving factor) |
| II_11_28 | wrong law | **recovered exactly**, reusing II_11_27's object from the library |

Velocity addition, I_32_17 and II_24_17 regressed during development and were recovered again after fix (e).

### Fresh test: the 19 Feynman laws never used anywhere before

| Engine on the same 19 laws | Recovered | Wrong laws |
|---|---|---|
| **V101 unchanged** (seed 1) | **15** | 0 |
| **V102** (seed 1 / seed 2) | **14 / 13** | 0 / 0 |

- **V102 is not better than V101 on fresh data.** The sign flaw doesn't occur in these 19 laws, so the fix has nothing to gain here.
- **V102 lost I_18_4 (and I_27_6 in seed 2) to the 150 s wall cap.** The extra starts and the generated names make it slower: 3–4 laws per seed hit the cap.
- **Generated names were used in 0 fresh recoveries.** They still don't name test_10 or I_16_6 (development); test_10 now runs out of budget.
- **The query cap was never hit.** V102 used about 105–112k queries in total per seed, against up to 337k for V101 on its own fresh set.
- **Level-2 transformations recovered 4 fresh laws in seed 1** (merge, compare, compare + merge, bridge). V101 recovers the same 4, plus I_18_4.
- **Library:** objects appear in 6 of seed 1's recoveries. The post-run ablation without the library recovers 5 of them anyway. **Reuse caused 1 recovery (I_12_11),** which without the library runs out of budget.
- **Replay:** `replay.py` re-checks all 50 recovered model trees, fresh and development, with V102 or V101 semantics per arm, standard library only.

## What this says

1. **The sign fix was right and necessary for correctness.** It turned two confident wrong laws into correct ones. Rival explanations couldn't do that, because they shared the flaw. The general lesson: a systematic error in the vocabulary has to be fixed at the source.
2. **Growing the naming vocabulary by the same verbs costs more time than it returned so far.** It recovered nothing new on the fresh set, and the targets it was built for (test_10, I_16_6) still fail. Naming by fitting from a few starting points is the bottleneck, not the vocabulary.
3. **The engine is now time-bound, not query-bound.** Fresh failures are mostly out of time (5 of 19 laws hit the cap in at least one arm). The next real gain is cheaper naming: for example, choosing a name by matching the numerical object's shape features before fitting, rather than fitting every candidate.

## NOT IMPLEMENTED, or implemented only partly (complete list)

1. **Generated names are still bounded.** Only one combination step, of one-factor maps; no deeper growth. test_10 (log|cot(y/2)|) and I_16_6 (artanh) are still not named.
2. **Naming is by least-squares fitting from a few starts.** That is the main time sink and the reason generated names are rarely reached. No smarter naming (shape matching, symbolic inversion of the numerical object) was built.
3. **The sign fix covers the (1 + k·u^p) factor only.** Other places where |·| is used (pow on |u|, the log|·| maps) are handled by the branch-connected inversion and abstention, not by a sign-correct continuation.
4. **No data-only arm.**
5. **No exact (rational) certificates.**
6. **No cost theorem.**
7. **No AI Feynman baseline.**
8. **No olympiad transfer.** It is overdue.
9. **No polymorphisms for the combinatorial engines.**
10. **The library ablation is post-run, on seed 1 only.**
11. **Two seeds only for V102; one seed for the V101 comparison.** Differences of one law are within the seed noise seen here.
12. **The wall cap (150 s) now decides several outcomes,** so results depend on machine speed despite the fit-counted budgets.
13. **Development fixes were made after seeing development results** (logged). II_11_27, II_11_28 and velocity addition are therefore not clean tests.
14. **Everything V101's list marks as open** (pairwise-only profile, coarse Thomsen test, chosen verb set) **is unchanged.**

## Files

- `code/`
  - `laws_v102.py`: frozen engine;
  - `dev_subset.py`: development driver;
  - `ablate_nolib.py`: post-run library ablation;
  - `FROZEN_SHA256.txt`: hash and fix log.
- `results/`: fresh rows for both engines, development rounds 1–3, libraries, ablation, metadata, expected tallies.
- `replay.py`: standard library only.
