# V103 · Naming discovered objects by the relation they satisfy

**13 December 2026** · Frozen before the new-law run (`code/laws_v103.py`; hash and development fixes in `code/FROZEN_SHA256.txt`). The 12-law test set was fixed and hashed before any V103 code ran on it (`code/newlaws.py`, `NEWLAWS_SHA256.txt`). The basis is `NAMING_INVESTIGATION.md`, following the collaborator's proposal to name new objects as defined functions or operations.

## What V103 adds to V102

- **Named bridges.** An exact *ladder* (web net) of measured equalities is built first. In the identity or one parameter-free coordinate of the vocabulary, the engine looks for an exact step law: a shift, a scaling, or a Möbius map, the last found as a null vector with a gap. The bridge is then *defined* as the canonical coordinate of that one-parameter group, for example log|(c − p)/(c − q)| from the fixed points p and q. It is verified like any bridge: lift on separate rectangles, return by monotonicity.
- **ODE-named pieces.** If the cheap start of the vocabulary fails, the engine looks for the sparsest polynomial relation P(t, g, g′) = 0, using exact oracle values and derivatives. It searches supports of 2–4 terms and accepts a relation only with a clear gap between the best and the next candidate. The piece is then *defined* as the solution through a measured point, checked on held-out oracle points, and evaluated by ODE integration. Integration stops at a singularity, where the engine abstains.
- **Inverse-named pieces,** as the last resort.
- **Reification within a law.** An object named during a law is offered first when naming that law's own pieces.
- **Separate before level 1.** When splitting is certified, Separate with naming runs before level-1 template fitting.
- **A shorter test:** a 75 s cap per law, applied to both arms.

## Results

### The 12 new laws (none from the Feynman set, which is used up)

| Law | V102 | **V103** | How V103 got it |
|---|---|---|---|
| Michaelis–Menten | ✓ | ✓ | Separate and name |
| Hill equation (n = 2.5) | ✓ | ✓ | library object from Michaelis–Menten |
| **Langevin paramagnet** | – (no name) | **✓** | **named by an ODE relation:** t²g′ = g² + 2tg − 1 in its own variables, which defines coth(x) − 1/x |
| Einstein heat capacity | – | – | no name (vocabulary, ODE relation and inverse all fail) |
| logistic growth | abstain | abstain | bridge found (V103 *named* it from the ladder as a Möbius coordinate), but the engine declined to predict some query points |
| Tsiolkovsky rocket | ✓ | ✓ | name (log) |
| gravitational time dilation | – (time) | – (time) | |
| Malus law | ✓ | ✓ | name (cos²) |
| Rydberg wavelength | ✓ | ✓ | level-2 transform |
| projectile maximum height | ✓ | ✓ | library object from Malus |
| modified Arrhenius | ✓ | ✓ | library object |
| Fermi–Dirac occupation | – (time) | – (time) | |
| **Total** | **7** | **8** | **No wrong laws in either arm** |

`replay.py` re-checks all 17 recovered model trees (new laws and development), standard library only. That includes the ODE-defined pieces, checked with a plain-Python Runge–Kutta integrator, and the named bridges.

### Development laws (exposed; these shaped the fixes)

| Law | Before (V102) | V103 |
|---|---|---|
| II_35_21 (tanh piece) | no name | **recovered**, named by t²g′ = g² − 1, in 0.7 s |
| test_10 | bridge found, not named | **recovered in 8 s, entirely by naming.** Bridge: canonical coordinate of the ladder's Möbius law in cos θ. One piece: an ODE relation. The other: the bridge object reused. |
| I_16_6 | unknown | unknown. The ladder law is found, but the data straddle its fixed point, so no single-valued bridge exists. Correctly not claimed. |
| test_1 | unknown | unknown. Two pieces cannot be measured inside the data box. |

## What this says

1. **Naming by a defining relation works as proposed,** and it is fast.
   - It recovered the one new law whose shape is outside the vocabulary (Langevin), and two development laws earlier versions never got.
   - It never produced a wrong law.
   - A named piece took about 1 s, against 60–90 s of failed fitting.
2. **The gain on new laws is one law (8 against 7).** The other four failures are:
   - **Time (2):** Fermi–Dirac and gravitational time dilation.
   - **Inversion near a pole (1):** logistic growth.
   - **No name (1):** Einstein heat capacity, which needs a richer relation than degree 2 with first derivatives.
3. **Objects become operations' material, as the proposal said.** In test_10, the named bridge is reused as a piece of the same law.

## NOT IMPLEMENTED, or only partly (complete list)

1. **Relation classes are small:** polynomial ODEs of first order with degrees ≤ 2 in t and g; ladder laws of shift, scaling or Möbius type in one parameter-free coordinate. No second-order or higher-degree relations (Einstein's function needs more), and no recurrences beyond Möbius.
2. **Ladders and exact derivatives need oracle access.** There is no data-only version.
3. **A named bridge must be single-valued on the data.** Data straddling a fixed point (I_16_6) are not handled with two charts.
4. **The inversion still struggles to step towards a pole** (logistic growth abstains on some query points). Both arms share this.
5. **ODE-named objects are not yet stored in the library.** Only closed-form names and named bridges are. So reuse of ODE names across laws was not tested.
6. **Typed objects other than functions are not built:** no sets, groups or relations as named objects, and no polymorphisms in the combinatorial engines. The investigation proposed these.
7. **No equality detection between names,** so the "same object, two names" law of operations is not implemented.
8. **The ODE evaluator is numerical integration (DOP853, rtol 1e-13).** Exactness is checked numerically, not proved.
9. **One seed, 12 laws.** A difference of one law is suggestive, not conclusive.
10. **Development fixes after seeing development results** (logged). test_10 and II_35_21 are not clean tests.
11. **The 75 s cap** decides two failures, so results depend on machine speed.
12. **Everything still open from V102's list:** no data-only arm, no exact certificates, no cost theorem, no AI Feynman baseline, no olympiad transfer.

## Files

- `code/`
  - `laws_v103.py`: frozen engine;
  - `newlaws.py`: the 12-law set, fixed before the run;
  - `FROZEN_SHA256.txt`, `NEWLAWS_SHA256.txt`.
- `results/`: rows for both arms and development, model trees, metadata, tallies.
- `replay.py`: standard library only.
- `NAMING_INVESTIGATION.md`: the investigation this version implements.
