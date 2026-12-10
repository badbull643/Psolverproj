# N212 plan (locked before any implementation run)
**Question.** Can the user's joint vocabulary-and-proof search,

  find F₁, …, F_k with T, D_F ⊢_𝓡 q,

be made into concrete algorithms with stated soundness, termination and completeness, and with one fragment
implemented in full?

## Deliverables
1. **ALGORITHMS.md**, containing:
   - the formal problem, with the non-degeneracy restriction: a fixed grammar G, fixed property schemas, and a
     bounded certifier C;
   - the generic algorithm CEGAR-Def;
   - the component interfaces;
   - theorems with proofs (soundness, termination, completeness relative to G, cover approximation, and
     degeneracy without the restriction);
   - the instantiation for each of the five operators, with complexity;
   - limitations.
2. **Reference implementation `cegar_def.py` for fragment F1, the residue fragment.**
   - **Variables:** integers.
   - **Query:** P(x̄) mod M ∉ S, with P an integer polynomial.
   - **Atoms:** the monomials of P, which 𝓡 treats as opaque.
   - **𝓡:** exact linear residue reasoning over the atoms. Implementation: enumerate atom residues mod M. Mirror:
     Lean `generalize` followed by `omega`.
   - **Grammar G_res:** residue relations on j-tuples of atoms modulo divisors d of M, of arity j = 1, 2, … up to
     the number of atoms. Each relation is certified by enumerating the variables' residues mod d.
   - **Selection:** among unused facts, the one with the largest (spurious countermodels excluded) / (arity).
     Ties go to lower arity, then to lower d, then to generation order.
3. **Lean check:** for every PROVED example, a theorem with the selected facts as hypotheses, proved by
   `generalize` + `omega`. The facts themselves are certified by exhaustive residue enumeration (justified in
   ALGORITHMS.md).

## Locked examples and expected outcomes
| example | query | expected outcome |
|---|---|---|
| X1 | (a² − b²) mod 4 ≠ 2 | PROVED with unary facts only |
| X2 | (a² + b²) mod 4 ≠ 3 | PROVED, unary |
| X3 | (a² + b² + c²) mod 8 ≠ 7 | PROVED, unary |
| X4 | x³ mod 9 ∈ {0, 1, 8} | PROVED, unary |
| X5 | (x² + y²) mod 4 ≠ 2 | **REFUTED**, with a genuine countermodel (this claim is false) |
| X6 | (x² − 2xy + y²) mod 4 ∈ {0, 1} | PROVED, needing at least one fact of arity ≥ 2 (unary facts allow the spurious model x² ≡ y² ≡ 1, xy ≡ 0) |

**Theory expectation:** the algorithm decides F1. It always ends PROVED or REFUTED, never OPEN.

Failures are reported as they occur.
