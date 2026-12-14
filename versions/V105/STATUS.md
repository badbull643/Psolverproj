# V105 · work in progress (not frozen)

**14 December 2026 · Claude.** Built under `DESIGN.md`, after Daniel approved it. Everything here is development work: nothing is frozen, and nothing has been tested on held-out problems.

## Done so far

### V105a · the term language (`psolve/terms.py`)
- **Problems, conditions and data are typed terms** that the engine can read: quantifiers, set-builder notation, count, sum, max and min, with `opaque(...)` as an escape hatch.
- **Fast evaluation:** each term is compiled to generated Python code. Sets and domains that do not change are built once.
- **"Prove ∀" questions** are a new kind: the engine searches for a counterexample.
- **The 31 development problems are re-encoded** in `encodings_T/`. All 29 encodable ones give the same answers as their V104 encodings at sizes 2 to 4, except that O02 at size 4 is still slower and times out.

### V105c, first part · naming learned constraint families (`psolve/naming.py`)
Anchor in the condition term, match the learned facts, predict the unseen instances and certify each one, then define.
- **C09:** after 7 learned requirements, the engine named `requires[sq]` (the cover set of each square) itself, generated the other 57 and certified them, and proved 5 in 2 rounds. Without naming it does not finish within the same 90 s; V104 needed 23 rounds.
- **C01:** it named the collinear-triple family from 40 learned forbidden sets, then predicted and certified the other 1,504. Proving 16 optimal is still out of reach in 90 s.

### Reification, library and reuse
- **A named family becomes an operation** that generates every constraint at once.
- **The procedure that produced it is stored** in the library, with its origin and payoff.
- **Transport:** C09 at 10 x 10 reused the stored procedure from 8 x 8, generating and certifying 100 requirements before any failure. It found 5, the known value, without proving optimality.
- **Across problems:** C11 (covering code) reused C09's procedure on a condition of the same shape, generating and certifying 64 Hamming-ball requirements immediately. It found 12, the optimum, without proving it.

### V105b, first part · descriptions rebuilt from verbs (`psolve/verbs.py`)
**Ablation recovery,** using the small-case sequences V104 computed, with every hand-coded description family removed.

**Verbs plus "is it constant?"** (compositions tried in order of size) rebuilt:
- O01, a double partial sum, which is C(n, 3);
- O04, the Fibonacci recurrence a(n) - (a(n-1) + a(n-2)) = 0;
- O05, the same recurrence in another form;
- O17, a(n) - a(n-3) = 1.

All four predictions are right. This route is slow: up to 50 s.

**Verb-built pieces with exact linear algebra:** shifts of the sequence times powers of n, and a null space to find a vanishing combination. In milliseconds it rebuilt O01, O04, O10 (Catalan, the case where V104's family gave a false certificate), O13 and O17, all with the right predictions. This one mechanism stands in for four hand-coded V104 families: polynomial, recurrence, quasi-polynomial and hypergeometric. O05 has too few terms (8) for the safety margin.

**In the solver** (`run.py`), the verb relation is now the first description step. The old families are a fallback that can be switched off with `PSOLVE_FAMILIES=0` for ablation runs. With them off, O13 is right from verbs alone. O10 and O05 had too few small cases in a 60 s test run alongside another job.

**Still hand-set here:** the shift and power limits (4 and 2), and the held-out margin.

### V105b, rest · verbs on terms (`psolve/termverbs.py`)
- **The verbs:** restrict, transform, collect, lift, combine, name, simplify (one-point rules) and compare.
  - Compare works by anti-unification: holes mark where two terms differ, and bound variables are renamed canonically.
  - Naming now builds its families as explicit verb compositions. The composition is recorded with each named object,
    for example `restrict(sq := i) . collect(e in ground) . transform(S -> {e})`.
- **Homogeneous relations are tried before ones with a constant part,** so the verbs need fewer terms. O10 (Catalan)
  is now described from 10 small cases.
- **Naming sequences:** every sequence described by a verb relation becomes a named library object, with its relation
  as the definition and 40 terms. Later builds can use these objects.

### Level-2 abstraction
When a requirement family is named, it is simplified and compared with the named families of other problems.
- A shared template with a hole becomes a level-2 object that lists its instances.
- In the development run, C09 `requires[sq]` and C11 `requires[w]` became one object, "family of sets defined by a
  relation R(x, i)": `setof(e in ground: R(e, i))`.
- What is shared is honest but thin: the hole is the whole relation. Using level-2 objects for matching, before a
  procedure is applied, is not built yet.

### Self-application
- **The schedule:** the stage order and time shares come from the engine's own record. The record notes which stage
  produced each answer it kept, weighted by the evidence strength, and is keyed by question kind and space. An empty
  record reproduces V104's schedule. After the run the record holds 16 keys, for example `max/Subsets: full 7.4 :
  small 1.0`.
- **Procedures:** stored procedures are tried in order of their record, 2·payoff + uses − misfits. Misfits are counted
  when a procedure fails to fit.
- **Probing:** what probing finds is named too. C01 at 8×8 names `forbidden[a,b,c]` (collinear triples), and at 7×7
  the stored procedure is reused, with all 824 sets certified (acceptance test 2).

### Audit fixes
- **Hypergeometric fits:** a null space of dimension above 1 now means "try a smaller degree", never "no fit".
- **Recurrences:** a singular recurrence system is not a certificate of no fit.
- **Near-zero sequences:** a sequence with fewer than 4 non-zero terms is not extrapolated, and all-zero equations do
  not count.
- **Held-out checks:** a description needs at least 3 of them.
- **A regression found and fixed:** the first version of the hypergeometric fix cost O10. The current version tries
  smaller degrees first, which fixes it.

### Development runs (track S, 90 s per problem, run one at a time, cloud workspace with 2 cores)

| Run | Families | Result | Misses |
|---|---|---|---|
| V104 frozen (dev_S_r3 plus fixes) | on | 27/31 | C02, O14 (outside), O02, O06 |
| T_r3 (before the O10 fix) | on | 26/31 | C02, O14, O02, O06, O10 |
| T_r4_nofam (ablation, verbs only) | **off** | 26/31 | C02, O14, O02, O06, **O05** (8 small cases, below the margin) |
| **T_r5 (final)** | on | **27/31** | C02, O14, O02, O06 |

- T_r4 changed during the run: the O10 verb fix landed before T_r4 reached the O problems.
- Evidence got stronger: C09 is now exact-structure, where V104 had search.

## Acceptance tests (DESIGN.md §9)

1. **Pass.** C09 names its cover family itself and proves 5 in 2 rounds (V104 took 23). Transport to 10×10 reuses
   the procedure and finds 5, but does not prove it within 90 s.
2. **Pass.** C01 names the line family (collinear triples) and reuses it at 7×7, where every set is certified.
3. **Pass.** C11 reuses C09's procedure, generating 64 Hamming-ball requirements, and the reuse is recorded. Level 2
   records both as one object.
4. **Partial.** With all four families removed, the verbs rebuild O01, O04, O10, O13 and O17. O05 still needs the
   families at 90 s.
5. **Pass.** 27/31, equal to V104 at the same budget, with no new misses.
6. **Fail.** HARDCODED.md is not shorter: 3 items removed, 1 demoted and about 9 added. See that file.

## Not done (carried to V106)
- Witness-directed composition of verbs, instead of composing in order of size.
- Using level-2 objects for matching before reuse.
- Deleting the numeric families.
- Real-number domains (O14) and finite sets of integers (C02).
- **A Qwen plumbing test of the term format:** `harness/` has the term guide and examples, and its smoke test catches
  `and`/`or` misuse with a clear message. It needs Daniel's computer.
