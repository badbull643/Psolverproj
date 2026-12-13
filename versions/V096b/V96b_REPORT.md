# V96b · Law discovery, made honest

**13 December 2026 · the re-test promised after V96. Protocol frozen before running (`code/laws_v96b.py`).**

## What changed from V96

| | V96 | V96b |
|---|---|---|
| laws | 12 chosen by me, alongside the engine's grammar | **20 drawn at random** (seed 96) from the 119 Feynman laws in PMLB (AI Feynman database) |
| irrelevant inputs | none | **one extra unused variable** per law |
| noise | none | condition B: **1% noise** |
| units | given | conditions A and B: given; condition C: **none** |
| engine | — | **unchanged from V96** (same grammar, 8 starts, snapping) |

- **Scoring:** on extrapolation only (every input beyond its published range). Clean data: exact to 10⁻⁶. Noisy data: within 1% of the true law.
- **The one new setting:** noisy fits are accepted at 5% training error.
- **Data source:** the 20 source metadata files (formula, ranges, units) are in `data/`.

## Results

| condition | engine | polynomial |
|---|---|---|
| A · clean, units | **10 / 20** | 3 / 20 |
| B · 1% noise, units | 8 / 20 | 0 / 20 |
| C · clean, no units | 7 / 20 | 3 / 20 |

**The honest number is half, not five-sixths.** On laws I did not choose, with a distractor variable, the V96 engine recovers 10 of 20 exactly from clean data with units. It recovers 8 of 20 with noise and 7 of 20 without units. Every condition-A formula is re-checked by `replay.py` on fresh extrapolation points, using the standard library only.

**What the polynomial baseline shows:** it fits the training range but almost never extrapolates (0–3 of 20).

### Recovered in condition A

- quantum hopping rate: 2Ed²k/ħ
- relativistic charge density: ρ₀/√(1 − v²/c²)
- magnetic energy: −μB cos θ
- radiation flux: εcE²
- magnetic moment: qvr/2
- Coulomb's law: q₁q₂/(4πεr²)
- potential energy: mgz
- torque: rF sin θ
- Larmor power: q²a²/(6πεc³)
- ideal-gas energy: (3/2)pV

### Why the other 10 failed (from the formulas; not tested separately)

| cause | laws |
|---|---|
| **missing operation: inverse trigonometric functions** | arcsin(λ/(nd)) · arccos(…) (test 10) |
| **missing operation: differences of variables** (translation structure) | G m₁m₂/((x₂−x₁)² + (y₂−y₁)² + (z₂−z₁)²) · G m₁m₂(1/r₂ − 1/r₁) |
| **missing operation: deeper composition** | 1/(e^u − 1) (Bose–Einstein) |
| **probably fitting effort,** as with Doppler in V96 | ω₀/(1 − v/c), which the grammar can express |
| **beyond a two-factor grammar** | test 11 (interference), test 16 (relativistic energy with potential), test 18 (cosmology), test 2 (orbit) |

- **Noise cost two laws** (the cos θ and sin θ ones).
- **Removing units cost three** (the relativistic one and the two trigonometric ones). Without units the engine cannot form dimensionless groups.

## What this says

1. **V96's 10 of 12 was inflated by my choice of laws.** The fair figure on a published benchmark is 10 of 20. That is still far above a generic fitter, and every success is an exact law that extrapolates perfectly.
2. **The failures again name the next operations,** and they are elementary ones from the theory:
   - **inverse functions** (the "reverse" verb);
   - **differences** (translation symmetry: "compare" positions rather than values);
   - **one more level of composition** ("repeat").

   This is the project's central idea working as intended: failure specifies what to add.
3. **Units matter but are not everything:** 7 of 20 without them, against 10 with them.

## Files

- `code/laws_v96b.py`, plus the V96 engine module.
- `data/`: the 20 PMLB metadata files.
- `results/`: all three conditions, the random selection, and the condition-A formulas.
- `python replay.py` uses the standard library only.
