# Shape of a Problem · V79a protocol (FROZEN)

Frozen 13 December 2026. The moves were built and hashed (`MOVES_FROZEN.sha256`, 04:52 UTC) **before** the user chose the problems. The problem encodings and runner were written after the choice and before any evaluation run. All code hashes are in `PROTOCOL.sha256`. Changes after freezing go in `DEVIATIONS.md`.

## Question

V78 found two hidden-symmetry gaps with no registered move: a grid boundary, and a multiplicative scaling. V79a adds:

- a **quotient generalised to grids** and to integer polynomial rules;
- a **multiplicative change of variables** (integers renamed by exponent vectors, classes mod m, cut back by the smallest representative of each class);
- a **generic local repair**.

It also tightens two registry entries:

- **certificates** now need explicit forbidden configurations;
- **protocols** now fix a timing tolerance.

The question: on problems the author did not choose, do the new moves fire exactly when their conditions hold, and do they pay against direct search at equal cost?

## Problems (chosen by the user from a shortlist that excluded the development cases)

| Problem | Sizes | Reference (scoring only) |
|---|---|---|
| Sidon sets in the n × n grid (all difference vectors distinct) | 6, 9, 12 | Direct search with a 240 s cap, run separately; "exact" if it completes |
| Corner-free sets in the n × n grid (no (x,y), (x+d,y), (x,y+d), d > 0) | 6, 9, 12 | As above |
| Multiplicative Sidon sets in [1, N] (no nontrivial ab = cd) | 30, 60, 100 | As above |
| **Control:** binary codes A(n,4) | 8, 9, 10 | 16, 20, 40 (Brouwer's tables) |

**Development cases (excluded from evaluation):** no-three-in-line, geometric progressions and Costas arrays. They were used to build and check the moves before freezing.

**Encoding note:** the control is labelled `kind = "cover"` because the frozen engine uses that label to sample hypercube symmetries. Its objective is maximisation.

## Policies

Equal budget, T = 60 s, one core, seed 0. The engine policy is fixed in `v79_engine.py`:

- direct search gets half the time (all of it when no other move is executable);
- the executable escalated moves share the rest equally, in the order quotient, change.multiplicative, group.orbits (with stabilizer descent);
- repair.local gets the last 15%.

**Competitor:** direct search alone, for the whole of T. **Ablation:** each executable move in the plan is disabled in turn.

## Tolerance (new, from V78)

Differences in time to reference under **0.1 s** are ties. Value differences always count.

## Hypotheses and pass criteria

- **H1 · Decisions.** The routine's gap and proposed moves match the predictions below. On the control, the new moves are **not** proposed.
- **H2 · Value.** Per problem, the engine beats direct search if it has a higher value at T at some size, or reaches the reference at least 0.1 s sooner at some size with no loss at any size. It loses if direct search is better on that basis. Otherwise it is "no difference".
- **H3 · New moves pay.** For each new move, disabling it lowers the engine's result (value, or time to reference beyond the tolerance) on at least one problem where it is executable.
- **H4 · Ablation classes:**
  - *core:* hurts on 2 or more problems;
  - *family-specific:* hurts on 1;
  - *dead weight:* hurts on none;
  - *untested:* never executable.
- **Stop rule.** If both new moves fail H3, record "the V78 missing moves did not pay on blind problems". Add no further move before a new frozen protocol.

## Author's predictions (pre-registered)

| Problem | Gap | Moves proposed | Prediction |
|---|---|---|---|
| Sidon in grid | translation, scaling, negation | quotient, group.orbits, repair | Quotient helps at n = 12 (modular constructions of 2-D Sidon sets are near-optimal); H2 pass |
| Corner-free | translation, scaling | quotient, group.orbits (transpose only), repair | Quotient weak (corner-free optima are not modular); H2 no difference |
| Multiplicative Sidon | scaling | change.multiplicative, repair | Change of variables plus repair gives near-optimal sets quickly; H2 pass at N = 100 |
| Codes A(n,4), control | none | group.orbits, repair; **no new moves** | H1 pass; orbits help at n = 10 (V77 found 40) |

## Out of scope

No claims of new mathematics. Qwen stays paused, and the human pilot stays with Daniel.
