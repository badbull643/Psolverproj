# Shape of a Problem · V78 report: first blind test of the move registry

13 December 2026 · Frozen protocol: [PROTOCOL.md](PROTOCOL.md) (hashes in PROTOCOL.sha256) · Deviations: [DEVIATIONS.md](DEVIATIONS.md)

## Setup in one paragraph

Daniel's collaborator chose four problems from a six-item shortlist: Costas arrays, no-three-in-line, sets without 3-term geometric progressions, and binary covering codes K(n,1). Three sizes each. The engine was frozen before any evaluation run:

- **Engine:** the invariance-gap routine, then the move registry, then whichever proposed moves have executors, with direct search given half the time.
- **Competitors:** generic direct search with the full time, and a standard row-wise specialist where one exists (Costas, no-three-in-line).
- **Budget:** 60 s per run, one core.
- **Ablation:** the engine with each executable move disabled in turn.

References were used only for scoring.

## Results

Value at 60 s, with time to reach the reference in brackets where it was reached.

| Problem | Size | Reference | Direct search | Specialist | **Engine** | Engine vs direct |
|---|---|---|---|---|---|---|
| Costas | 10 | 10 | 10 (0.02 s) | 10 (0.00 s) | 10 (0.03 s) | tie |
| Costas | 14 | 14 | 13 | **14 (0.45 s)** | 14 (30.6 s) | **better** |
| Costas | 18 | 18 | 16 | **18 (15.9 s)** | 17 | **better** |
| No-three-in-line | 8 | 16 | 15 | **16 (0.75 s)** | 16 (30.0 s) | **better** |
| No-three-in-line | 12 | 24 | 21 | 22 | **24 (30.1 s)** | **better** |
| No-three-in-line | 16 | 32 | 26 | 26 | **30** | **better** |
| Geometric progressions | 30 | 23 (exact) | 23 | – | 23 | tie (identical by construction) |
| Geometric progressions | 60 | 46 (exact) | 46 | – | 46 | tie (identical by construction) |
| Geometric progressions | 120 | 89 (unproved; 300 s run) | 89 | – | 89 | tie (identical by construction) |
| Covering K(n,1) | 6 | 12 | 12 (0.02 s) | – | 12 (0.02 s) | tie |
| Covering K(n,1) | 7 | 16 | 16 (0.00 s) | – | 16 (0.01 s) | tie |
| Covering K(n,1) | 8 | 32 | 32 (0.00 s) | – | 32 (0.01 s) | tie |

For both grid problems the engine's best came from **orbit languages of the square's symmetry group** (the "30 s" times are when the engine switched from direct search to orbits). All sets were re-verified; see `results/V78_summary.csv`.

## Hypotheses

| | Verdict | Notes |
|---|---|---|
| **H1 · decisions** | **Pass** | For every problem the routine produced the pre-registered symmetries, gap and blocked moves. The quotient was blocked on all four for the predicted reasons. `reify.certificate` was proposed but not executable, as predicted (a registry imprecision). Not predicted: `cancel.boundary` was proposed for geometric progressions without anything to follow it. |
| **H2 · value** | **Pass on Costas and no-three-in-line; no difference on the other two** (post hoc reading) | Under the frozen rule, which has no timing tolerance, geometric progressions "pass" and covering "fails", both by 1 to 6 ms ([DEVIATIONS](DEVIATIONS.md) §2). Neither reading is a real difference. |
| **H3 · cost rule** | **Overhead bounded and small** | When the engine did not help, it matched direct search in value. It lost only milliseconds (the analysis step) or the half-budget it spent elsewhere, which never cost value here. |
| **H4 · ablation** (post hoc) | `group.orbits` **core** (hurts on Costas and no-three-in-line); `restrict.stabilizer` **dead weight**; `count.size_witness` **dead weight** | Frozen reading: size witness "core" and stabilizer "family-specific", by 2 ms differences ([DEVIATIONS](DEVIATIONS.md) §2). The quotient, cancel, residues and certificates were **untested**: never executable here. |
| **Stop rule** | **Not triggered** | |

## Against the author's predictions

- **No-three-in-line:** the prediction was a pass at n = 16. The result was better than that. The engine beat direct search at all three sizes and beat the **specialist** at 12 and 16, finding an optimal 24-point set at n = 12 where both others stalled at 21 and 22.
- **Costas:** the prediction was a fail. The engine did beat generic direct search at 14 and 18, but the specialist beat both. So "symmetric Costas arrays are rare" was the wrong reason: orbit languages of the square's group helped generic search, but row-wise backtracking is simply the better tool.
- **Covering codes:** the prediction was a pass at n = 7 and 8. Wrong: direct search, which branches on the most-constrained vector first, reached every reference within milliseconds, so there was nothing left to gain.
- **Geometric progressions:** the prediction was no difference. Correct, trivially: nothing was executable.

## What this says about the moves (your earlier question)

- **One move transferred and carried the result:** orbit languages (*group*). It was decisive on both grid problems, which the user chose, not the author.
- **Two moves did nothing measurable here:** stabilizer descent (*restrict*) and the size witness (*count*). The size witness was valuable in V77, where orbit languages were large and many were closed without search. Here the groups were small (8 elements, or sampled), and it never changed an outcome. On present evidence it is family-specific, not core.
- **The V77 star, the quotient, did not apply anywhere**, for the reasons its conditions state (no interval domain with integer linear rules). The conditions did their job: they stopped an unsafe move three times. But for these problems the registry has **no move for the gaps it found**: translations and scalings broken by a grid boundary, and a multiplicative scaling gap. Those are the clearest candidates for new moves, for example a quotient for grids (Z² → Z_p²), or a change of variables to exponent vectors. Under the protocol they are recorded here, not added.
- **Certificates were proposed but could not run**, because these problems were given as validity oracles, not as explicit forbidden configurations. The registry's requirement for `reify.certificate` is too loose and should say "explicit forbidden configurations".

## Limits

- Four problems and three sizes each: a small sample. Results with a 60 s cap can depend on machine speed.
- The engine and baselines are simple Python. The specialist baselines are standard but not state of the art. Covering codes had no specialist.
- The frozen H2 and H4 rules lacked a timing tolerance. The conclusions use a post hoc tolerance of 0.1 s, and both readings are published.
- The predictions were pre-registered by the engine's author, not independently by Daniel.
- No new mathematics. All reference values were already known, except the unproved 89 for N = 120.

## Next

1. **Fix the registry where V78 showed it is loose:** certificates need explicit configurations, and a timing tolerance belongs in the protocol.
2. **The missing moves V78 identified**, each to be proposed with conditions and tested under a new frozen protocol: a grid quotient, and a multiplicative change of variables.
3. **Construct then repair**, to combine orbit languages with the specialist on Costas arrays, where neither alone is best.
4. **The open V79 implication experiment** from the V76 handover.
