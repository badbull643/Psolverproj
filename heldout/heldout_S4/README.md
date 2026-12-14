# Held-out S4 (one problem, solver-only track)

- **Engine:** V114, frozen at tag `V114`, and run unchanged.
- **Problem:** HMMT November 2026 Guts 23 (the divisorful set). The contest is after Claude's training data.
- **Why this one:** exhaustive search at the stated size (sets of 25 numbers) is impossible. The engine has to reason
  from small cases.
- **Encoding:** literal, by Claude, committed before the run; no bounds are added. The answer is looked up after the
  run.
- **Budget:** 10 minutes.
