# V80 deviations log

## 1 · The fixed time slots removed the time-split confound, but a shared random-number stream remains (found after the runs)

All moves draw from one random-number generator, so disabling a move shifts the random choices of the moves after it. Example: rectangle-free grids at n = 10 reach 28 with the quotient enabled and 32 without it. The quotient's own stage gain there is 0, so the difference is not its effect.

The attribution of record is therefore the **stage gain** in each engine trace (H3). The ablation (H4) is reported, but read with this confound in mind. A future engine should give each move its own seeded generator.

No code was changed after freezing: `sha256sum -c PROTOCOL.sha256` passes.
