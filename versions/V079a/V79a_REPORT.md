# Shape of a Problem · V79a report: the two missing moves, tested blind

13 December 2026 · Frozen protocol: [PROTOCOL.md](PROTOCOL.md) · Moves frozen before the problems were chosen: MOVES_FROZEN.sha256 · Deviations: [DEVIATIONS.md](DEVIATIONS.md)

## What was tested

V78 found two hidden-symmetry gaps with no registered move. V79a built moves for them, froze the code, and only then asked the user to choose problems:

- a **quotient generalised to grids and to polynomial rules**: wrap the grid onto a torus Z_M², search symmetric sets there, then cut a window back out;
- a **multiplicative change of variables**: rename integers by their prime-exponent vectors, take classes mod m, and keep the smallest number in each class.

It also tightened the registry (certificates need explicit configurations), made local repair generic, and fixed a 0.1 s timing tolerance in advance.

**Problems (the user's choice):**

- **Evaluation:** Sidon sets in a grid, corner-free sets, multiplicative Sidon sets.
- **Control:** binary codes A(n,4), where the new moves must not fire.

**Budget:** 60 s per run, engine against direct search at equal cost, with ablation.

## Results

Value at 60 s. "Reference" is a separate 240 s direct-search run (exact where marked), or the literature for codes.

| Problem | Size | Reference | Direct | **Engine** | Stage that produced the engine's best |
|---|---|---|---|---|---|
| Sidon in grid | 6 | 9 (exact) | 9 | 9 | direct search |
| Sidon in grid | 9 | 13 | 13 | 13 | direct search |
| Sidon in grid | 12 | 16 | 16 (51.6 s) | **16 (41.8 s)** | orbit languages |
| Corner-free | 6 | 22 (exact) | 22 | 22 | direct search |
| Corner-free | 9 | 40 | 37 | **43** | orbit languages (transpose-symmetric) |
| Corner-free | 12 | 54 | 54 | **63** | orbit languages (transpose-symmetric) |
| Multiplicative Sidon | 30 | 17 (exact) | 17 | 17 | direct search |
| Multiplicative Sidon | 60 | 29 | 27 | 28 | local repair |
| Multiplicative Sidon | 100 | 37 | 36 | **42** | local repair |
| Codes A(n,4), control | 8 | 16 | 16 | 16 | direct search |
| Codes A(n,4), control | 9 | 20 | 16 | **20** | orbit languages |
| Codes A(n,4), control | 10 | 40 | 32 | **40** | orbit languages |

Three of the engine's values (corner-free 43 and 63, multiplicative Sidon 42) exceed our own 240 s reference runs. We do not know the true optima, so no record is claimed.

## Hypotheses

| | Frozen verdict | What the stage trace shows |
|---|---|---|
| **H1 · decisions** | **Pass** | The gaps and proposals matched every prediction. On the control, neither new move was proposed. |
| **H2 · engine vs direct** | **Pass on all four problems** | True, but the gains came from orbit languages and repair, not from the new moves. |
| **H3 · new moves pay** | Quotient **fail**; change of variables **pass** | **Neither new move ever improved the incumbent at any size.** The change of variables "passes" only because disabling it changes the time split, so repair starts from a different set (DEVIATIONS §2). |
| **H4 · ablation** | orbits **core**, repair **core**, change of variables **family-specific**, quotient **dead weight** | Orbits genuinely produced the best on three problems. Repair genuinely did on one (multiplicative Sidon); its other "core" verdicts are time-split effects. |
| **Stop rule** | Not triggered under the frozen H3 | **Triggered in substance:** by stage attribution, both missing moves failed to pay on blind problems. |

The stop rule's consequence is that no further move is added before a new frozen protocol. That has to be decided on the substance, not on a time-split artifact, so the **stop rule is treated as triggered**.

## Against the predictions

- **Grid Sidon sets:** the prediction was that the quotient would help at n = 12. **Wrong.** The quotient produced nothing better than direct search. The win at 12 came from orbit languages of the square's symmetries.
- **Corner-free sets:** the prediction was a weak quotient and no difference. Half right: the quotient was weak, but orbit languages under the **transpose alone** gave large gains (63 against 54 at n = 12). I did not foresee that a single reflection symmetry would carry this much.
- **Multiplicative Sidon sets:** the prediction was that the change of variables plus repair would win at N = 100. The engine did win, but **repair** produced it. The section-by-classes construction was never better than direct search.
- **Control:** the prediction was quiet new moves and helpful orbits. **Right on both.**

## What this says

1. **The conditions work, and the constructions don't (yet).** Both new moves fired exactly where their requirements held and stayed quiet on the control. As generators of good sets, both were dead weight on these problems. This matches the V77 lesson that a witness shows a move exists, not that it pays, now confirmed blind.
2. **Two cheap moves keep transferring:**
   - **Orbit languages** (*group*): decisive on 5 of the 7 blind problems so far in V78 and V79a, including one with a single reflection symmetry.
   - **Local repair**: decisive where the problem has no symmetry at all (multiplicative Sidon).
3. **A protocol lesson.** An ablation that removes a move also changes how the remaining time is split, which can make a useless move look useful. Future protocols should give each move a fixed time slot, or attribute gains stage by stage.

## Exploratory (Costas arrays, a development case; not part of the frozen test)

Construct-then-repair (`explore/costas_repair.json`), 60 s in total per method:

| n | Construction | Construction then repair | Direct search then repair | Specialist |
|---|---|---|---|---|
| 14 | 14 | 14 | 13 | 14 |
| 18 | 17 | 17 | 16 | 18 |
| 20 | **19** | 19 | 18 | 18 |

- Repair added nothing on top of the construction.
- At n = 20 the orbit-language construction beat the specialist (19 against 18), the reverse of n = 18.

This is one run per size, so treat it as a lead, not a result.

## Limits

- 60 s caps on one core, one seed. Most references are unproved 240 s runs.
- Simple Python implementations. No specialist exists here for these four problems.
- The predictions were written by the author.
- The new moves' constructions are basic: one cyclic group per language, a few moduli, smallest representatives. A stronger construction might pay. Testing that is a new protocol, not a reinterpretation of this one.

## Next

1. **Stop adding moves** (stop rule). Instead, fix the ablation design (fixed time slots, stage attribution), and re-test the *existing* registry on a further blind set.
2. **Understand why orbit languages under small groups work.** Corner-free sets with transpose symmetry, and codes with sampled groups, are the cleanest cases.
3. **The open V79b implication experiment** from the V76 handover.
