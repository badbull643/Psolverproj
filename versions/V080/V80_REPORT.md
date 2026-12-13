# Shape of a Problem · V80: short blind retest with fixed time slots

13 December 2026 · Frozen: [PROTOCOL.md](PROTOCOL.md) · [DEVIATIONS.md](DEVIATIONS.md) · The V79a registry, unchanged (stop rule: no new moves)

## Results

30 s per run. The engine gives each move a fixed T/5 slot, and the stage gain is what each move added to the best answer.

| Problem | Size | Reference | Direct | **Engine** | Stage gains in the engine run |
|---|---|---|---|---|---|
| Rectangle-free grid | 10 | 34 (literature) | 19 | **28** | quotient +0, orbits **+9**, repair +0 |
| Rectangle-free grid | 13 | 52 (literature) | 25 | **45** | quotient **+4**, orbits **+16**, repair +0 |
| No x + y = 3z in 1..N | 60 | 30 (exact) | 30 | 30 | quotient +0, repair +0 |
| No x + y = 3z in 1..N | 150 | 67 (90 s run) | 67 | **75** | quotient **+8**, repair +0 |

At N = 150 the quotient produced the **odd numbers**: 75, against 67 for both direct search and the 90 s reference. (x + y is even and 3z is odd, so no solution exists.) The value is consistent with the exact N/2 found at N = 60.

## Verdicts

| | Verdict |
|---|---|
| **H2 · engine vs direct** | **Pass on both problems** (rectangles at both sizes; x + y = 3z at N = 150) |
| **H3 · stage gain > 0** (attribution of record) | **Quotient: pass** (+8 on x + y = 3z, +4 on rectangles). **Orbits: pass** (+9, +16). **Repair: fail**: it gained 0 whenever orbits or the quotient had run first, though it did gain +8 and +11 when orbits were disabled |
| **H4 · disabling hurts** | Quotient: yes on x + y = 3z (75 → 67). Orbits: yes on rectangles (45 → 36, 28 → 27). Repair: no. Read with DEVIATIONS §1: the shared random stream makes single ablation runs noisy |

## Against the predictions

- **x + y = 3z:** the prediction was that the quotient would help. **Right.**
- **Rectangle-free grids:** the prediction was that the quotient would help at n = 13 (the projective-plane optimum is modular). **Partly right:** it added 4, but orbits under the square's symmetries did most of the work (+16), and the engine still ended 7 below the optimum of 52.

## What V78–V80 now say together

1. **The quotient pays on interval problems with integer linear rules**: Golomb rulers and sum-free sets in V77, and x + y = 3z here. **It does not pay on grids** (Sidon and corner-free sets in V79a), apart from a small gain on rectangle-free grids. So V79a's "the quotient never pays" was too broad. The accurate statement is that it pays where its original design case holds.
2. **Orbit languages are the one move that has paid on almost every symmetric blind problem:** 6 of 7 (no-three-in-line, Costas arrays, corner-free sets, grid Sidon sets, codes, rectangle-free grids). The exception is covering codes, where direct search was already instant. A working explanation, untested: an orbit language shrinks the search to about 1/|G| of the variables (n²/8 for the square's group). Symmetric optima appear to be common at these sizes, so the smaller search finishes where direct search stalls.
3. **Repair substitutes rather than adds.** It helps when nothing structured has run (multiplicative Sidon sets in V79a; rectangles with orbits disabled here), and adds nothing after a good construction.
4. **The stop rule stays.** No new move was added or needed for this retest.

## Limits

- Two problems, two sizes, 30 s, one seed. The x + y = 3z reference at N = 150 is unproved.
- The shared random stream confounds single ablation runs (DEVIATIONS §1).
- The explanation for orbit languages is a hypothesis.
