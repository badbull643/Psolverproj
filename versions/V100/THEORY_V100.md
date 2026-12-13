# V100 · Theory: certificates for levels of abstraction

13 December 2026 · Status: short proofs of the certificates V100 uses. Each is a standard or elementary fact, stated in the project's terms. No priority is claimed.

## Setting

- A law is y = f(x) on a box X of raw variables.
- The engine never searches for f directly. It searches for a representation r(x): here the dimensionless groups π(x), with the scale removed, y' = y / s(x).
- A *level* is a family of operations applied to a representation:
  - **level 1:** products and sums of one-group factors;
  - **level 1.5:** compositions OUT ∘ (two-group template);
  - **level 2:** bridges, meaning an invertible map φ of the output, plus one-group maps ψ_g of the inputs, with φ(y') = C + Σ_g ψ_g(π_g).
- A *certificate* for a level is a finite, checkable configuration of observations. No member of that level can reproduce it.

V100 uses four kinds of failure, following the V23 review (iv):
- the representation lost information;
- the vocabulary is missing an operation;
- the cost was too high (out of time);
- the search was inconclusive.

Only the first two are certified.

## Proposition 1 · Lost information (anchor rule)

Let F = {x, x′ : π(x) = π(x′)} be a fibre of the reduction. Suppose y′(x) ≠ y′(x′) for some x, x′ in one fibre. Then no function G of the groups satisfies y′ = G(π) on X. In particular, no operation at any level that acts on π and on the output can recover the law.

**Proof.** G(π(x)) = G(π(x′)), but y′(x) ≠ y′(x′). ∎

**Use.** The oracle moves x along directions d with N d = 0, which keeps every group fixed. If y′ changes, the engine returns to the raw variables, because climbing levels on π cannot help.

This is the V23 rule ("if y depends only on anchor a(x), it cannot recover distinctions that a already lost"), now executable.

## Proposition 2 · Separability certificates (V98)

If y′(a, b) = g(a) h(b), then every rectangle satisfies y′(a,b) · y′(c,d) = y′(a,d) · y′(c,b). If y′(a, b) = g(a) + h(b), then y′(a,b) + y′(c,d) = y′(a,d) + y′(c,b).

A rectangle violating both identities therefore certifies that level 1 cannot reproduce the law on these two groups, **for any one-group factors whatever**, not only those in the grammar. ∎

## Proposition 3 · Thomsen certificate for the bridge level (classical)

Suppose y′(a, b) = F(g(a) + h(b)) with F injective. Take points x₁, x₂, z in the a-domain and u, v, w in the b-domain such that

- y′(x₁, w) = y′(z, v), and
- y′(z, u) = y′(x₂, w).

Then y′(x₁, u) = y′(x₂, v).

**Proof.** By injectivity of F, the hypotheses give g(x₁) + h(w) = g(z) + h(v) and g(z) + h(u) = g(x₂) + h(w). Adding the two equations and cancelling g(z) + h(w) gives g(x₁) + h(u) = g(x₂) + h(v). Apply F. ∎

**Consequence.** One configuration with the two equalities and an unequal conclusion proves that **no** bridge exists for this pair, whatever the families of F, g and h.

The certificate is independent of the grammar. It is exactly the V27-style statement that an entire next level cannot help.

**What it does not give.** The converse, that the Thomsen condition plus regularity implies a representation F(g + h), is the classical theorem of additive conjoint measurement (Krantz, Luce, Suppes and Tversky 1971) and of hexagonal 3-webs in web geometry (Blaschke and Thomsen). V100 does not rely on it. A passing Thomsen test is treated as evidence, and the bridge must still be constructed and checked.

**Global, not local (found in V100's verification).** The certificate concerns a representation on the whole sampled domain.

Web curvature (Blaschke), b = ∂²_{XY} ln|F_X/F_Y|, vanishes exactly where the law is *locally* a quasi-sum. A law can be a quasi-sum on each piece of the domain and still have no global representation. An example:
- The distance law gives y′ = sqrt((a−1)² + (c−b)²).
- In the pair (b, c) it is a function of c − b, so locally it is a quasi-sum.
- But sqrt(k + t²) does not separate t from −t. Once the data cross c = b, no injective F works on the whole domain.

The Thomsen certificate fires there correctly, while the local curvature is zero. A violated Thomsen configuration therefore rules out a *global* bridge, not a piecewise one.

**How the engine finds a configuration.**
1. Fix x₁, the current b value (called y1 in the code), and the two step values x2 and x3 (written x₂ and z above).
2. Solve y′(x₁, y2) = y′(x2, y1) and y′(x₁, y3) = y′(x3, y1) for y2 and y3, by bracketing and Brent's method using oracle values. The value is used only if exactly one root exists in the bracket.
3. Compare y′(x2, y3) with y′(x3, y2).

## Proposition 4 · Construction from the witness

A bridge must satisfy φ(A) + φ(B) = φ(C) + φ(D) on every rectangle, writing A = y′(a,b), B = y′(c,d), C = y′(a,d), D = y′(c,b). The failing rectangles of Proposition 2 are therefore exactly the equations φ must satisfy.

The engine fits φ to these equations directly, normalised by the spread of φ so that a constant φ is not a solution. It then checks:
- **lift:** the equations hold on 8 fresh rectangles;
- **return:** φ is strictly monotone on the observed range, so y′ = φ⁻¹(C + Σ ψ_g).

This is "aim construction at the witness" from DIRECTION_AT_V65, instead of enumerating and then filtering.

## Remark · Joint lifts (V23)

The ψ_g are found on separate one-group slices through one base point. Each slice can succeed while the sum fails, for instance if a third group interacts with the pair.

The engine therefore checks the assembled model jointly:
- on all training rows, after inversion;
- on fresh oracle points that move several groups at once.

Joint rejections are counted in `joint_rejected`.

## What remains open

- **A cost theorem linking a witness to the price of the next rung** (the A-strand success criterion) is still not proved. The "price of sharing" template from the tensor notes (P2) is the most promising route. One way to read the bridge level: φ is a shared hub that pays for itself only when it serves several groups at once.
- **The certificates here are numerical.** Oracle values are floating point, with tolerances of 1e-6 to 1e-8. Unlike the exact rational certificates of V77, they are evidence of the configuration, not exact proofs.
