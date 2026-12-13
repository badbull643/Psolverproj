# V79a deviations log

Frozen: 2026-12-13T04:56:26Z. Entries below are changes after freezing.

## 1 · Analysis script written after freezing (no engine or runner change)

`code/analyze_v79.py` was written while the runs were in progress, before reading their results. It implements the frozen H2, H3 and H4 rules with the frozen 0.1 s tolerance. `sha256sum -c PROTOCOL.sha256` passes.

## 2 · The ablation rule confounds a move with the engine's time allocation (found after the runs)

Disabling a move also changes how the remaining time is split. With no escalated move executable, direct search gets T minus the repair reserve instead of half of it. So "removing X hurts" can mean "direct search got a different amount of time", not "X contributed".

The engine's stage-by-stage trace shows which stage improved the incumbent:

- **change.multiplicative never improved the incumbent at any size.** Its frozen H3 "pass" (42 against 40 at N = 100 with it disabled) comes from repair starting from a different direct-search result. It is an artifact of the time split.
- **The quotient never improved the incumbent at any size.**
- **repair.local** improved the incumbent only on multiplicative Sidon sets (N = 60 and 100). Its other "hurts" verdicts are time-split effects.
- **group.orbits** improved the incumbent on grid Sidon sets (n = 12), corner-free sets (n = 9, 12) and codes (n = 9, 10).

Both readings are reported. The frozen verdicts are in `results/V79_verdicts.json`, and the stage attribution is in the report. A future protocol should fix per-move time slots, or attribute by stage, so that ablation measures the move itself.

## 3 · Exploratory, not part of the frozen test

`explore/costas_repair.*` holds a construct-then-repair trial on Costas arrays, run after the evaluation runs finished. It is exploratory, and Costas was a development case.
