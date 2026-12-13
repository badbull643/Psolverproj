# V94 · Payoff-based time sharing

**13 December 2026 · the last missing piece of the selection rule identified in V93.**

## The cause, found while writing the fix

- **The old rule** scored each operation as gain per second plus a fixed exploration bonus (0.5 × √(log n / tries)).
- **The scales didn't match:** for Lennard-Jones the gain rates are small numbers, so the bonus dominated. Operations were therefore chosen almost uniformly, and harmful ones (splicing) received a full share of time.

## The rule (`share_choice` in `code/engine_v94.py`, fixed before running)

- **Normalised rates:** each operation's rate is gain per second divided by the best operation's rate.
- **A small exploration bonus** (0.15 × √(log n / tries)).
- **Unproductive operations lose their share.** An operation tried at least 3 times without any gain gets only a 3% chance. It is never switched off, and the witnesses can still request it.

## Test: splicing put back in on purpose (Lennard-Jones 8–26, 5 s; LJ 38, 30 s)

| | seeds 3000 | seeds 4000 |
|---|---|---|
| V93 as frozen (splicing, old rule) | 12 | — |
| V93 with splicing removed by hand (exploratory, V93) | 16 | 16 |
| **V94: splicing in, new rule** | **16** | **16** |
| V91 B2 | 18 | 17 |

- **The engine now protects itself.** With every operation available, the new rule reached the same result as removing the harmful operation by hand. Splicing's share of time fell to 4% and 8%.
- **The most time went to local repair** (39–61%) and grow (21–23%).
- **B2 remains 1–2 sizes ahead.** These are single runs per size.
- **Lennard-Jones 38 is still not found.**

## Files

- `code/engine_v94.py` and `code/run_v94.py`.
- `results/`: the result rows and every configuration.
- `replay.py` recomputes every energy with the standard library only.
