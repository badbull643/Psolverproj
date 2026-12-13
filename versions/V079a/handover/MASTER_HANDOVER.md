# Shape of a Problem · Continue after V79a

**For Daniel · 13 December 2026**

## What happened

V78's blind test found two hidden-symmetry gaps with no move: grid boundaries, and multiplicative scaling. V79a built a move for each, froze the code, and only then had your collaborator choose the test problems: grid Sidon sets, corner-free sets and multiplicative Sidon sets, with binary codes as a control. The protocol fixed a timing tolerance in advance.

## Findings

- **Both new moves fired exactly when their conditions held**, and stayed quiet on the control.
- **Neither produced a better answer than direct search at any size.** The frozen ablation rule credits the change of variables at one size, but the stage trace shows that is an artifact of how the time was split (V79a/DEVIATIONS.md §2). **The stop rule is treated as triggered.**
- **Orbit languages and generic local repair carried every win:**
  - corner-free sets 63 against 54 (n = 12), under the transpose alone;
  - codes 40 against 32 (n = 10);
  - multiplicative Sidon sets 42 against 36 (N = 100).

  Some values exceed our own 240 s reference runs. The true optima are unknown here, so no record is claimed.
- **Exploratory:** on Costas arrays at n = 20, the orbit construction beat the row-wise specialist (19 against 18). It lost at n = 18. One run each.

## Proposed next steps

1. **Fix the ablation design:** fixed per-move time slots, or stage-by-stage attribution. Then re-test the *existing* registry on a fresh blind set. Add no new moves (stop rule).
2. **Study why orbit languages under small groups work**, for example on corner-free sets with a single reflection.
3. **V79b:** the frozen implication experiment from the V76 handover, still open.

Qwen stays paused and the human pilot stays with you.
