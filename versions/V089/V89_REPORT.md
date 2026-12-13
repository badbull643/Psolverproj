# V89 · Exact symmetric solving, automatic symmetry choice, and the square-free 9 × 9 ceiling

**13 December 2026 · follows V88's three causes of the gap. All tests kept short.**

## 1 + 2 · The V89 engine (frozen before running; `code/engine_v89.py`)

Two changes from V87, and nothing else:

- **(a) Exact symmetric solving:** the symmetry stage now solves each symmetry-reduced problem exactly (one variable per orbit), coarsest family first.
- **(b) Automatic symmetry choice in huge groups:** it keeps only *semiregular* symmetries, ones that move every element in cycles of equal length. These are found among 3,000 random group elements. Small groups use all of their subgroups, as before.

Same 25 s per problem, the nine V87 problems plus rectangle-free 10 and 13:

| problem | V89 | V87 engine | CP-SAT (V87) | known |
|---|---|---|---|---|
| **rectangle-free 13** | **52** | 36 | — | 52 (optimum) |
| **rectangle-free 10** | **33** | 27 | — | 34 |
| **square-free 12** | **82** | 80 | 84 | — |
| cap set F₃⁵ | **38 (worse)** | 42 | 45 | 45 |
| binary code n=10 d=3 | 64 | 64 | 71 | 72 |
| tiles, 3-AP-free, Sidon, timetable | 16, 30, 11, 40 | same | 16, 30, 12, 40 | — |
| random graph, random hypergraph | 33, 43 | same (no symmetry) | 43, 47 | — |

- **Rectangle-free 13 now reaches the known optimum automatically.** The semiregular rule found the row-and-column cyclic shift that V88 had to pick by hand. Its exact solve gave 52, up from 36.
- **Rectangle-free 10 rose from 27 to 33.** Here the symmetry stage itself gave little (20), and the gain came from repair, so this is weaker evidence.
- **Cap set got worse (42 → 38).** In AGL(5,3), the group of all affine maps of F₃⁵, the semiregular elements found were only coarse ones, and they lost the families that V87's random sampling happened to use. So semiregularity is a good rule for some groups, not all.
- **Codes:** no change. The known best code of this size (72) is not linear, and our families don't reach it.
- **No change where there is no symmetry,** as expected.

## 3 · Square-free 9 × 9: a proved symmetry ceiling (`code/squarefree9.py`)

- **The optimum is 51, proved.** HiGHS solved it in 240 s, using block cuts: every k × k block holds at most f(k), the exact values f = 3, 7, 12, 17, 24, 32, 41 for k = 2–8, computed in the same run.
  - V88's 50 was not optimal.
  - These are small values of a natural sequence; they may well be tabulated already (not checked).
- **The best symmetric answer is 49** (V88: every family proved ≤ 49). So symmetry falls short by exactly 2, and that gap is proved.
- **The 51-point optimum found is far from symmetric under every grid symmetry.** The number of cells that differ from its mirror image or rotation is 22 (transpose), 26 (row or column flip), 28 (180° turn), 34 (90° turn) and 44 (anti-transpose).

```
. # # # # # . # .
# . # . # . # # #
# # . . # # # . #
# . . # . # . # #
# . # # # # . . #
# # . # . . # # #
. # # # . . # . #
# # . . # . . # #
. # # . # # # # .
```

- **The planned "closest-to-symmetric optimum" search was inconclusive.** With 60 s per symmetry, the solver mostly could not find any 51-point answer under the extra constraint. Other optima might be more symmetric than this one, so that question stays open.

## What this adds to V88's answer

1. **Exact symmetric solving is now a built-in move,** and the evidence that it helps holds up: it gave the gains on square-free 12 and rectangle-free 13.
2. **Choosing symmetries:** semiregular selection is a real, general improvement for products of permutation groups (grids with row and column freedom), shown by rectangle-free 13. It is a regression for affine groups like the cap set's. The next version should keep both rules: semiregular elements plus random subgroups.
3. **Genuine ceilings exist and can be proved:** square-free 9 × 9 is optimal at 51, while every symmetric answer is at most 49. The known optimum found looks unstructured rather than "symmetric with a few defects". So when symmetry genuinely stops, small repairs are not enough here, and some other organising principle is needed, if there is one.

## Files

- `code/engine_v89.py` and `code/squarefree9.py`.
- `results/`: the result rows and all answers.
- `python replay.py` uses the standard library only.
