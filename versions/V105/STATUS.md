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

## Still to do
1. **V105b, the rest:** typed verbs for objects other than sequences (sets, conditions), and witness-directed composition instead of size order.
2. **Naming sequences.**
3. **Level-2 abstraction:** cover sets, lines and Hamming balls recognised as one kind of object.
4. **Self-application.**
5. **V105d:** ablation-recovery tests, and shrinking `HARDCODED.md`.
6. **The Qwen format guide** for the term language.
7. **The development-suite run on the term format.**
8. **Freeze.**
