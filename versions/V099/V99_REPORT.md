# V99 · Closing the loop: certified failure → generated operation → retry

**13 December 2026 · design frozen before the evaluation run (`code/laws_v99.py`, hash in `code/FROZEN_SHA256.txt`).**

## The idea

V98 could prove that a law cannot be built as a product or sum of separate parts, and name the missing kind of operation, but it had no way to add that operation.

V99 closes the loop with no list of operations chosen by us:

1. **Certificates (V98, widened).** With three or more relevant groups, the separability test now runs on every pair.
2. **Generated operations.** A non-separable certificate on groups (i, j) makes the engine compose its own grammar (V26 Combine/Transform; V77 verbs *compose* and *reverse*).
   - It applies every existing factor function, plus the *reverse* of each (exp→log, sin→arcsin, cos→arccos), to every existing two-factor template that uses both groups.
   - That gives 400 candidate operations for a pair.
3. **Return obligation.** The certificate is applied to the generated operations themselves. A candidate is kept only if its random instances are also non-separable. **75 of the 400 were thrown out before any fitting** (for example, a power of a product, or the log of a product).
4. **Retry.** The survivors are fitted cheapest first, in the time left of the same 30 s budget.

## Results (30 s per law, scored on extrapolation as in V96b/V98)

| set | V98 | **V99** |
|---|---|---|
| **fresh holdout**: 20 Feynman laws never used before (seed 99) | 10 | **11** |
| the 7 laws V98 certified as missing an operation (exposed; they motivated V99) | 0 | **3** |

**Formulas found by generated operations** (all exact on new points outside the training range; `replay.py` checks them):

| law | true form | operation the engine built |
|---|---|---|
| I_26_2 (**fresh**) | θ₁ = arcsin(n·sin θ₂) | reverse(sin) ∘ [power × sin] |
| I_30_5 | arcsin(λ/(n·d)) | reverse(sin) ∘ [power × power] |
| test_18 | ρ₀ = 3/(8πG)·(c²k/r² + H²) | (1 + w)^b ∘ [power × power] |
| test_7 | H = sqrt(8πGρ/3 − αc²/d²) | (1 + w)^½ ∘ [power × power] |

- **No regressions:** V99 recovered every law V98 recovered on the fresh set.
- **The pairwise certificates were new information:** they proved three fresh laws with 3+ groups non-separable that V98 could only leave uncertified, among them the distance formula √((x₂−x₁)² + (y₂−y₁)²).

## What still fails, and why

- **Laws that need two nested compositions are out of reach:**
  - velocity addition (u+v)/(1+uv/c²), which appears in both sets;
  - test_10 and test_15, which use cos θ − v/c inside a ratio;
  - test_8, with 1 − cos θ inside a ratio;
  - I_15_3t and the distance formula, which need differences of variables.

  They end as **"uncertified: out of time (composition)"**. Only 23 to 50 of the 325 generated operations could be fitted in 30 s, so the engine can no longer claim the operations are missing. It says honestly that it didn't finish.
- **One near-miss is counted as a failure:** II_11_27, nα/(1 − nα/3).
  - The engine found 3/|1 − 3/(nα)|, which is exactly right inside the training range.
  - The absolute value inside the (1 + w)^b form flips the sign beyond the pole, so it fails extrapolation.
  - V98 had certified this law; V99 turned it into a "wrong law". This shows that a larger operation space can also produce a plausible fit that is wrong outside the data.
- **Cost:** 1,249 oracle queries on the fresh set, against 907 for V98.

## What this says

1. **The loop works when the missing operation is one composition step away.** In those cases a certificate was turned into a working operation automatically: 1 new law on the fresh holdout and 3 on the motivating set. No operation was chosen per law.
2. **Self-application paid off twice.** The certificate pruned the generated operations before fitting (19% removed), and it led to new certificates on harder laws.
3. **The next bottleneck has moved, not vanished.**
   - The certificate tells the engine *which kind* of operation is missing.
   - The space it generates grows fast (325 shapes for one pair), and depth 2 would be far larger.
   - Ranking within that space, or a second certificate run on what remains once the first composition is fixed (peeling one layer at a time), is the next step.
   - The absolute value in (1 + w)^b is a grammar flaw: it should be replaced by a sign-preserving form.

## Deviations, logged

- **Smoke-test fix before any law data:** duplicate commuted templates removed.
- **First launch crashed** on every row. The certificate wrapper called itself, and one law raised inside eval outside arcsin's domain. Both were fixed with no change to the design; the logs are in `results/aborted_launches/first_launch_crashed`.
- **The relaunch as detached jobs was stopped by the environment** after 2 laws per arm; it was discarded and rerun in one cell (`results/aborted_launches/detached_relaunch_stopped`).
- **The 7 certified laws are exposed;** only the fresh holdout is a clean test.

## Files

- `code/laws_v99.py`, plus the V96, V96b and V98 modules.
- `results/`: per-law rows, logs and recovered formulas.
- `data/`: PMLB metadata for the recovered laws.
- `python replay.py` uses the standard library only.
