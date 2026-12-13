# V101 · Theory for the generated-level solver

13 December 2026. These are short proofs of the facts the solver relies on. Each is elementary or classical; no priority is claimed. Propositions 1–4 of `THEORY_V100.md` (lost information, separability, Thomsen with its global-versus-local remark, construction from the witness) still apply.

## Proposition 1 · Input-only maps cannot change a separability verdict (a law of the operations)

Let ψ be a bijection of the a-axis, and set f̃(a′, b) = f(ψ⁻¹(a′), b).

A rectangle for f̃ is {a′₁, a′₂} × {b₁, b₂}. It uses exactly the four measured points of the rectangle {ψ⁻¹(a′₁), ψ⁻¹(a′₂)} × {b₁, b₂} for f. So the additive and multiplicative defects of the two rectangles are equal. In the same way, every Thomsen configuration for f̃ corresponds to one for f, with equal values.

So reparametrising one input never turns a certified non-separable or non-quasi-sum pair into a separable one. ∎

**Use.** The verb Transform(input, m) is not generated against a separability obligation. The engine records this as a law of its own operations, applying the framework to itself, rather than searching that space.

## Proposition 2 · The bridge as the null vector of the witness system

Suppose y′(a, b) = F(g(a) + h(b)) on a domain, with F injective, and let φ = F⁻¹. Then every rectangle satisfies

φ(A) + φ(B) − φ(C) − φ(D) = 0.

The constant function also satisfies this system.

Write φ ≈ Σ cᵢ Bᵢ in a spline basis, and stack the rows (Bᵢ(A) + Bᵢ(B) − Bᵢ(C) − Bᵢ(D))ᵢ for many rectangles into a matrix M. Then M c ≈ 0. Restricted to the complement of the constants, the smallest singular vector of M recovers φ up to an affine map. Its accuracy is limited only by the spline approximation of φ on the observed range.

The engine discovers the bridge this way **without any family of candidate functions**. Only afterwards does it name the curve from its vocabulary, and the name is then verified exactly:
- **lift:** rectangle defect below 1e-7 on separate rectangles;
- **return:** strictly monotone on the range, hence invertible.

If the smallest relative singular value exceeds 1e-3, no smooth bridge is approximated and none is named.

This is the point of "aim construction at the witness": the object is determined by the failure data, and the vocabulary only names it.

## Proposition 3 · Compare with a reference slice

Suppose y′(a, b) = k(b) · G(a, b). Then the ratio y′(a, b) / y′(a*, b) = G(a, b) / G(a*, b) removes the factor k(b) exactly. The same holds for differences when y′ = k(b) + G.

The slice s(b) = y′(a*, b) is a function of the remaining inputs, so it becomes a problem of its own: a derived object, reified and solved by the same solver.

The return is immediate: y′ = s(b) · child(a, b), or y′ = s(b) + child(a, b).

## Proposition 4 · Bounded regress by a progress measure

Each pair of inputs carries a certified class, ranked:
- 0 for additive or multiplicative;
- 1 for quasi-sum;
- 1.5 for unknown;
- 2 for not a quasi-sum.

The node's score is the sum of the pair ranks plus 0.25 × (number of inputs). A generated transformation is accepted only if the child's score is strictly lower.

The score is a non-negative multiple of 0.25 and it strictly decreases, so any chain of accepted transformations is finite. The solver also caps depth at 3. This is the "explicit progress measure" that the origins notes required to limit the regress.

It is a numerical certificate on finitely many tests, not a proof about the whole domain.

## Remark · Rival explanations

Two models that fit the same training data and pass the same oracle checks may still differ outside the training box, which is where scoring happens. The engine compares their predictions on the query inputs alone, never on labels, and abstains if they disagree.

## Open

- **A cost theorem.** None was proved.
- **Exact (rational) versions of the certificates.**
- **A sufficiency direction for the spline bridge.** A small singular value is evidence, not proof, that a bridge exists.
