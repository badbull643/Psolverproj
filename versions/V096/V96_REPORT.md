# V96 · Law discovery: the stretch problem where structure should matter most

**13 December 2026 · protocol frozen before running (`code/laws_v96.py`).**

## Set-up

- **12 laws:**
  - 11 physics laws, chosen so that between them they need power laws, sums, and functions (sin, exp, square root) of combined variables;
  - 1 stress case expected to fail: relativistic velocity addition, which depends on two ratios and does not separate.
- **Data:** 50 noise-free training points in one range. **Scoring only on 200 points in an extrapolation range never seen** (the V76 lesson that fitting is not finding). Recovered means a maximum relative error below 10⁻⁶ there.
- **Given to the engine:** the data and the units of each variable. Constants (G, c, R, ε, g) appear as variables with fixed values. Supplying units is a real hint and is recorded as such; it is the standard set-up in law discovery.
- **Operations, all from the unified grammar:**
  - **quotient:** dimensional analysis reduces the problem to dimensionless groups;
  - **transform:** a power, (1 + k·u^a)^b, exp, sin or cos of a group;
  - **combine:** products and sums of two factors;
  - **name:** snap fitted constants to simple fractions.

  Compositions are tried simplest first. A failed fit is the witness that moves on to the next composition. 36 compositions with one group; 131 with two.
- **Comparisons:**
  - polynomial regression, degree ≤ 3;
  - the same engine without the quotient: a power law in the raw variables, then the grammar on single raw variables.

## Results (extrapolation, never-seen range)

| law | engine | without quotient | polynomial | recovered form |
|---|---|---|---|---|
| Kepler's third law | ✓ | ✓ | ✗ | 2π · a^{3/2} (GM)^{−1/2} |
| pendulum period | ✓ | ✓ | ✗ | 2π √(L/g) |
| spring–mass period | ✓ | ✓ | ✗ | 2π √(m/k) |
| Newton's gravity | ✓ | ✓ | ✗ | G m₁m₂/r² |
| Coulomb's law | ✓ | ✓ | ✗ | q₁q₂/(4πεr²) (constant 0.0796 = 1/4π) |
| ideal gas | ✓ | ✓ | ✗ | nRT/V |
| kinetic + potential energy | ✓ | ✗ | ✓ | ½mv² + mgh |
| projectile range | ✓ | ✗ | ✗ | (v²/g) sin(2θ) |
| relativistic energy | ✓ | ✗ | ✗ | mv² (c/v)² (1 − (c/v)^{−2})^{−1/2}, i.e. mc²/√(1 − v²/c²) |
| exponential decay | ✓ | ✗ | ✗ | x₀ e^{−t/τ} |
| relativistic Doppler | ✗ (see below) | ✗ | ✗ | — |
| velocity addition (stress case) | ✗ | ✗ | ✗ | — |
| **total** | **10 / 12** | 6 / 12 | 1 / 12 | |

- **Every recovered formula is exact.** It is algebraically the true law, with constants snapped to simple values (2π, 1/2, 2, −1, 1/4π). `replay.py` re-checks each one on 200 fresh points in the extrapolation range, using the standard library only.
- **The quotient decided four laws:** energy, range, relativistic energy and decay. Without dimensional analysis the engine recovered only the pure power laws, 6 of 12. Polynomial regression fits the training data but fails to extrapolate on everything that isn't itself a polynomial.

### Doppler: the grammar could express it, the fitting failed (exploratory diagnostic, after the run)

With the frozen 8 random starts, the fit of the right composition (a product of two (1 + k·u^a)^b factors) stalled at a training error of 10⁻⁵. With 64 starts it is exact, with extrapolation error 9 × 10⁻¹⁶. It also found an **equivalent but different form:** f₀(1 + β)/√(1 − β²) instead of f₀√((1 + β)/(1 − β)), with β = v/c. So the missing piece was search effort on the constants, not the set of operations.

### Velocity addition: a genuine limit

(u + w)/(1 + uw/c²) depends on two dimensionless groups that do not separate into a product or a sum. The grammar has no operation for that. This is the case that would need a further move, for example testing how the formula behaves under symmetries of the inputs, as the AI Feynman approach does. That is not built.

## What this says for the project

- **This is the clearest evidence so far that the simpler elementary operations matter, and matter more than search.** Quotient (dimensional analysis), transform and combine recovered 10 exact laws, where a generic fitter recovered 1.
- **It mirrors the combinatorial finding from V88.** There, symmetry got us to the right family and exact solving finished the job. Here, the quotient gets us to the right variables and the grammar finishes the job. When it fails, it fails for an identifiable reason: too little fitting effort (Doppler), or a missing operation (non-separable functions of two groups).
- **Limits:** the data are noise-free, the laws are textbook laws, and the units are given. Next for this domain would be noisy data, no units, and laws the grammar was not designed around.

## Files

- `code/laws_v96.py`: the laws, the engine and the comparisons.
- `results/v96.jsonl`, `v96_formulas.json` and `v96_doppler_diagnostic.json`.
- `python replay.py` uses the standard library only.
