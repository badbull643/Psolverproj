# Shape of a Problem · Move registry (prepared for V78)

13 December 2026 · Code: `moves.py` (standard library only) · Tables: `outputs/P_move_registry.csv`, `outputs/P_move_proposals.csv`

## Why a registry

Your question was whether some elementary operations transfer badly, or whether there are too many. To answer it, each operation must state when it is safe and what it costs, so that its use can be measured and it can be switched off. The registry does three things:

- It makes every move declare its **requirements** as tests on *computed* features of the problem (symmetries, the gap, constraint type), never on the problem's name.
- It marks moves as **core** or **derived**, a derived move being a declared composition of core moves. Disabling a core move blocks everything built from it.
- It always proposes **direct search** as the competitor, so the cost rule from V77 is built in.

## The moves

| Move | Elementary family | Kind | Requires | V77 evidence |
|---|---|---|---|---|
| compare.symmetry_gap | compare | core | nothing | Right rule on 6 of 6 problems |
| search.direct | baseline | core | nothing | Won on 3-term progressions; lost on Golomb at 15 and 16 marks |
| group.orbits | group | core | the problem has a non-trivial symmetry | 9 known optima found; stalls on symmetry-poor optima |
| count.size_witness | count | core | the problem has a non-trivial symmetry | 41,287 languages closed; the multiple-of-7 witness |
| reify.certificate | reify | core | the problem has a non-trivial symmetry | 284 of 284 closures exact |
| restrict.stabilizer | restrict | core | a symmetry, plus a current best answer | Diagnosed symmetry-poor incumbents; no improvement |
| cancel.boundary | cancel | core | a gap, and an interval domain | Golomb, sum-free, 3-term progressions |
| group.residues | group | core | integer linear constraints (lifting lemma) | As above |
| **quotient** | compose(cancel, group) | **derived** | gap, interval, integer linear | Golomb success; sum-free success; **lost** on 3-term progressions |
| repair.local | compose(construct, search) | derived | a current best answer | Odd-cycle powers only; generic version not built |

## What it proposes on seven problems

The seventh problem is new: sets with no 3-term **geometric** progression (x·z = y²), a non-linear rule.

| Problem | Gap | Moves available (besides compare and direct search) |
|---|---|---|
| Golomb / Sidon | translation, scaling, negation | orbits (reflection only), size witness, certificates, **quotient** |
| No 3-term progression | translation, scaling, negation | the same |
| Sum-free | scaling, negation | **quotient** only (the problem itself has no symmetry) |
| Cap set, binary code, odd-cycle power | none | orbits, size witness, certificates |
| **No geometric progression** | scaling, negation | **none**: the gap exists, but the quotient is blocked because the rule is not linear |

The last row is what the conditions are for. The routine sees a hidden symmetry (scaling) but has no safe move for it. The natural candidate is a change of variables: taking logarithms, or exponent vectors of prime factorisations, turns x·z = y² into an additive rule. **That move is not in the registry, and V78 should not add it before testing.** If a V78 problem needs it, its absence will be recorded as a gap in the move set.

Disabling `group.residues` blocks `quotient` on every problem that used it, and nothing else. That is the shape the ablation will measure.

## Limits

- Requirements are checked from the empirical symmetry tests in `invariance_gap.py`, which use a fixed small family of maps.
- "Direct search" means problem-specific code in V77. A single generic direct search should be fixed in the V78 protocol.
- Costs are recorded as descriptions, not yet as calibrated numbers. V78 will measure them.
