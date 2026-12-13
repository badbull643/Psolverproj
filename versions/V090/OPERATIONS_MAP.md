# V90 · The simpler elementary operations, and where they could work outside combinatorics

**13 December 2026 · a theory audit, no new experiments.** The collaborator asked to move to non-combinatorial problems, and to see how the simpler elementary operations from our earlier theory could be used there. Sources were read directly from the archive chain:
- V26 report (in V63's `Reading/`) and `Origins/MASTER_HANDOVER.md` §6;
- V67 plan;
- V76 report;
- V77 `MOVES_AND_WITNESSES.md`;
- V78 `MOVE_REGISTRY.md`;
- the strategy guide.

## 1 · What the theory actually says

**The grammar (V26).** Seven families of typed operations, each with a legality condition and a "return obligation": what must be proved to get back to the original question.

| Family | Typical operations | Its obligation |
|---|---|---|
| Combine | pair, product, compose, sum | the types must be compatible |
| Separate | project, **restrict**, delete, partition | a forgotten distinction may be unrecoverable |
| Transform | map, substitute, permute, **change coordinates** | the domain and the degree bound must survive |
| Compare | equality, order, distance, test a relation | state exactly where equality is required |
| Collect | form a family; **reify** operations as objects | actions can become arguments |
| Abstract | **quotient**, invariants, equivalence classes | the discarded relations must be respected |
| Repeat | iterate, recurse, closure, limits | a rank bound or a convergence proof |

V26 states that this is **not** a minimal or complete basis. The verbs alone don't choose the structure; the menu still supplies it.

**The working verbs (V67, V77):** collect, compose, reverse, compare, combine, restrict, group, cancel, repeat, count, reify and name. Derived moves are compositions:
- **quotient** = group, then cancel;
- **orbit language** = group, then restrict;
- **repair** = construct, then search.

**Three principles that recur:**
1. **A failure can name the next operation** (V26, V76). A failed proof leaves an obligation, or a failed split leaves conflicting groups, and the next operation must address exactly that.
2. **A witness names one property, and the next move changes only that property** (V77).
3. **Charge the full cost and compare with direct methods** (V77 onward). V8–V25 lost many such comparisons. Their losses are recorded and stay relevant.

## 2 · What V78–V89 actually used

Almost all the recent engine work lives in three verbs:
- **group** (orbits);
- **restrict** (symmetric families, stabilisers);
- **group + cancel** (the quotient).

Plus compare (the symmetry gap), count (size witnesses), reify (certificates) and repair. Everything else is unused in the engine:
- **transform:** the change-of-variables move was *identified as missing* in V78, for geometric progressions, and never built;
- **separate and combine:** decomposition;
- **repeat:** iteration and closure;
- **reverse:** working backwards from the goal;
- **name.**

The one clear success outside symmetry was **restrict + count** in V85: "any block of a corner-free set is itself corner-free, so it holds at most f(k)". This inherited bound let CP-SAT prove values it could not reach without it, and V89 reused it to prove square-free 9 × 9 = 51. That is a simple operation pair, and it is domain-independent.

## 3 · Where the simpler operations would apply outside combinatorics

Each row pairs an operation with the domain it suits. The evidence column says what earlier versions already showed, so nothing is claimed beyond it.

| Operation | Natural non-combinatorial use | Earlier evidence in this project |
|---|---|---|
| **Transform** (change variables) | Products into sums (logarithms); polar or rotated coordinates; substitutions in equations and integrals | V78 found the gap (geometric progressions) but built no move. V20: changing representation removed an integration obstruction on 6 of 20 cases. |
| **Abstract / quotient** | Scaling symmetry gives dimensionless variables (dimensional analysis); residues mod M give Diophantine obstructions | V77–V80: the quotient worked on integer linear rules. V26: residue classes resolve cases that no polynomial invariant can. |
| **Restrict + count** (inherited bounds) | Bounds from sub-regions or sub-systems, in packing, scheduling, physical systems | V85 and V89: block cuts gave exact proofs. |
| **Separate + combine** (decomposition) | Separable equations and objectives, block-diagonal systems, independent sub-models | V8–V9: exact counting by factorisation (18/24 → 24/24). |
| **Compare** (what differs, what is conserved) | Invariants and conservation laws; laws recovered from data | V26: separating invariants for reachability, with proved degree bounds. V76: failure intervals found linear laws from data. |
| **Repeat** | Fixed points, recurrences, iteration until convergence | V23: recurrences and monotonicity certificates. V26: closure. |
| **Reverse** | Backwards from the goal, inverse problems | V17–V19 and V26: recursing on proof obligations. |
| **Reify / collect** | Treat maps as objects (symmetry groups of equations, Galois groups) | V21–V22: Galois groups and resolvents, with costs recorded honestly. |

**Two warnings from the archive carry over unchanged:**
- **A supplied menu can contain the insight** (V24–V26 say this repeatedly). In each test, record what was given to the engine.
- **Fitting data is not finding the law.** V76's first plans made 58 errors on 780 new inputs, while a simpler rule made none. Any law-discovery test needs held-out data beyond the range it was fitted on.

## 4 · Three candidate first domains, ranked

1. **Continuous geometric optimisation: points on a sphere** (the Thomson problem: minimise electrostatic energy), **or circles packed in a square.**
   - **Why first:** it asks V88's exact question in a continuous setting: how far does symmetry get, and what closes the rest?
   - **Operations tested:** group/restrict (symmetric configurations), transform (coordinates), repeat (local relaxation), separate (shells or layers) and restrict + count (bounds from sub-regions).
   - **References:** tables of best-known configurations are published.
   - **Baseline:** random restarts with a standard local optimiser.
2. **Law discovery from data** (physical or engineering formulas).
   - **Operations tested:** compare, transform, combine, and the quotient by scaling symmetry (dimensional analysis).
   - **Design:** it builds directly on V76, with held-out data outside the fitted range as the test.
   - **Baseline:** plain polynomial or generic symbolic regression.
3. **Algebra and number theory:** Diophantine equations and functional equations.
   - **Operations tested:** quotient (mod M obstructions), transform (substitution), repeat and reverse.
   - **Design:** this matches the strategy guide's periodic olympiad transfer tests (last run at N154).

**Recommendation:** start with 1. It is the closest continuation of V88–V89, has public reference values, gives quick exact checks of validity (distances and energies), and tests at least four of the simpler operations at once.
