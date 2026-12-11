# Shape of a Problem · V30
## Deriving nonlinear measurements from coupled witness obligations
11 December 2026 · Internal mathematical and executable checkpoint

**Question.** If several answers must work together, can the inequalities that define a correct answer tell us which nonlinear quantity to measure?

In one example the algorithm received three expanded polynomial inequalities on two outputs. It recovered h=xy−z. A single measurement of h suffices. Every linear observation that supports a polynomial answer needs all three dimensions. In a second example, removing a constraint changed the task completely. A common upper bound became a valid measurement even though the two input polynomials vary independently.

The search discovered exact expressions in a supplied polynomial language. Its main success cases were deliberately constructed to admit a common expression. Conventional extraction recovered the same 19 nonconstant primary solutions faster. The strongest mathematical distinction in this checkpoint is between **forcing variation** and **allowing slack**. The constraints decide which parts of a proposed answer actually need to be reconstructed.

## 1. A worked example

In case A2 write the three inequalities as

    u + v ≥ F₁
    u − 2v ≥ F₂
    −2u + v ≥ F₃.

The algorithm receives only the matrix of coefficients and three expanded polynomials from inputs.json. Their sum is −3. Let the nonnegative differences between the left and right sides be r₁,r₂,r₃. Their sum is 3, hence all are bounded everywhere. Each is a polynomial if the answers are polynomial. A bounded polynomial on all of real space is constant, as seen by restricting to a line where the highest homogeneous part survives. Thus the constraints force every nonconstant coefficient of the answer.

Saturating the first two inequalities gives v=(F₁−F₂)/3 and u=(2F₁+F₂)/3. The third slack is exactly 3. Decomposing the resulting polynomials gives

    h = xy−z
    u = h² + 2h + 3
    v = h³ − h + 1.

The gradient of h is (y,x,−1). Its values span three dimensions, and the same holds for the gradient of u, which is a nonzero polynomial multiple of this vector. If a direction annihilates the latter everywhere it annihilates the former by the polynomial integral-domain property. A linear observation losing any direction therefore fails. This is a dimension result. Directly computing xy−z still reads all three inputs.

## 2. Two general results about coupled answers

### 2.1 Extending V29 to simultaneous affine constraints

Let x range over the unit box centred at zero. The observer sees Mx and returns a vector w. For each i require

    bᵢ·w ≥ aᵢ·x + cᵢ.

Let S be the row space of M. Consider the nonnegative dependencies λ≥0 with Σλᵢ bᵢ=0. It suffices to use one generator per extreme ray of this polyhedral cone. The exact condition for an arbitrary witness function to exist is the following. For every such ray there must exist pᵢ in S for the indices of positive weight, possibly different on different rays, satisfying

    Σ λᵢ pᵢ = 0,
    Σ λᵢ (cᵢ + ‖aᵢ−pᵢ‖₁) ≤ 0.

**Proof.** On a fixed nonempty observation fibre replace each right side by its maximum on the fibre. Farkas' lemma characterises simultaneous feasibility by nonpositivity of every nonnegative dependency acting on these maxima. To check a ray on all fibres, independently choose one box point xᵢ for each active row and require Mxᵢ to agree across them. Maximise the weighted sum of the right sides. For a reference row, attach free multipliers to M(xᵢ−x_ref)=0 for all other rows. The resulting corrections to the objective coefficients lie in S and sum to zero. Conversely every such list of corrections is attainable by choosing preimages under M transpose. Writing them as λᵢpᵢ gives the displayed formula by box maximisation and LP strong duality. The primal is feasible and compact. Satisfying all rays makes the robust system feasible on each fibre. For a definite choice take its unique minimum Euclidean norm solution. Empty dependency cones in the sense of having only the zero vector impose no conditions.

For a lower and an upper bound on one scalar, opposite output coefficients yield the V29 pair formula after reversing the sign of the upper inequality. With coupled outputs, dependencies can require more than two rows. In the plane, u≥x, v≥y, −u−v≥−x−y−2 on the unit square [−1,1]² admit every pair of robust inequalities without observation. Together they require u≥1, v≥1 and u+v≤0 when blind. Observing x suffices via u=x,v=1. This is a concrete failure of pairwise reasoning. The ray formula is an analytic extension, outside the timed experiment.

### 2.2 When coupled polynomial constraints force the unknown answer

For the executable study let x range over all of real n-space, B be any fixed real matrix, and f a polynomial vector. Seek polynomial w with Bw≥f. Suppose λ≥0, λᵀB=0 and −λᵀf is constant. If negative it proves impossibility. Otherwise every slack on the positive support of λ is bounded and therefore constant. A collection of such dependencies can force enough rows to span the output space. In that case the entire nonconstant part of w is forced. Recover it by a left inverse on spanning forced rows. Any remaining constant and unforced inequalities still require checks.

The implementation handles a single strictly positive dependency spanning the left kernel and B of full column rank. With one extra row, saturating an independent row basis leaves exactly one slack. Its value is the total weighted slack divided by that remaining positive weight. This proves feasibility whenever the total is nonnegative. For general overdetermined systems one must check compatibility and feasible constants separately.

**Assumption check.** A bounded domain defeats the argument. With −1≤x≤1, both w=0 and w=x solve −1≤w≤1. Bounded nonconstant polynomials are available there. On the entire real line, allowing arbitrary functions likewise permits sin(x). The forced-variation conclusions apply to polynomial answers on unbounded real space.

## 3. Constructing the measurement

Let W be the recovered vector. Adding constants has no effect on the existence of a common measurement. We ask whether Wᵢ=Pᵢ(h) for polynomial h and univariate polynomial Pᵢ. The primary cap is degree four on h. Working coefficients are rational. The decoder degree is limited only by the identity.

**Linear reference.** Stack the coefficient vectors of all gradients of all Wᵢ as rows. The rank equals the minimum number of linear measurements. Necessity follows because every direction in the observation kernel must annihilate every directional derivative. Conversely, vanishing directional derivatives make W constant along the kernel. A linear right inverse on the image then gives a polynomial decoder. This argument counts real scalars. It assumes exact measurements and ignores the cost of acquiring each input.

**Derivative-guided search.** If Wᵢ=Pᵢ(h), then every gradient is parallel to ∇h wherever defined in the algebraic sense that all two-by-two minors vanish identically. A nonzero minor between any two output gradients proves failure at every degree. Otherwise take one nonconstant component F. For a candidate degree d, the conditions

    ∂ᵢF ∂ⱼh − ∂ⱼF ∂ᵢh = 0

are linear equations in the unknown coefficients of h. The program builds the coefficient matrix for all monomials through d excluding constants, extracts a kernel basis, and tests exact univariate composition on each basis vector. Degrees must divide the degrees of every nonconstant output. A nonzero kernel alone would only give a necessary condition. A miss of the implemented basis search is reported as a miss. Verification is by exact substitution into every decoder. This turns the requirement of one shared measurement into equations on the measurement itself.

**Conventional comparison with a completeness argument.** Select a nonconstant F. If deg h=d, write m=deg F/d. Normalise h to have leading coefficient one in graded lexicographic order and constant zero, absorbing these changes into the decoder. The leading monomial of F must be the m-th power of the leading monomial of h. Its coefficient c is the leading decoder coefficient. Starting with that monomial, recover h from the high-degree part of F.

If H is the current initial part of h and t the leading missing term, the leading term of F−cH^m is cm times the leading monomial of H to power m−1 times t, provided t has positive degree. Indeed the leading term of h^m−H^m follows by factoring the difference of powers, and all lower decoder powers have degree at most (m−1)d. Divide out this forced factor and repeat. A negative exponent or a failed decoder check rules out that d. At most the number of nonconstant monomials through degree d can be added. In characteristic zero these divisions are valid. A rational F yields rational normalised candidates even if the initial decomposition was over the reals. The final decoder is recovered by successive leading-term subtraction. This argument makes the root comparison exhaustive for the stated scalar polynomial grammar and cap.

A separate ablation restricts h to a single monomial. The same decoder and degree checks apply. The two full searches share the preprocessing and decoder. Agreement is corroboration within one computational stack.

## 4. Frozen experiment and costs

The 30 systems consist of 20 constructed examples in ten pairs and ten controls. For each hidden expression the two variants change the outer functions, output coupling and slack. The first pair of outer degrees is two and three. The second uses two and four, so the latent measurement need not be the only possible choice. The public generator records all choices. Only expanded right sides and B go to the reduction and search. This design tests reconstruction under known structure. It gives no independent estimate of discovery on unknown mathematics.

| Primary outcome | Systems |
|---|---:|
| Verified nonconstant scalar measurement through degree four | 19 |
| Constant answer | 1 |
| Two independent output gradients, excluding all polynomial scalar encodings | 4 |
| Degree cap misses | 2 |
| Negative total slack, no feasible answer | 1 |
| Initial reduction unavailable | 3 |

Among the 19 nonconstant successes, 14 require three linear measurements and five require one. In particular the search also returned ordinary linear measurements where suitable. The rank-three group contains seven paired constructions, so those fourteen results are correlated. The four obstruction controls are planes, area_length, symmetric and shared_factor. In the last, xy and xz share a factor, yet their gradient minors do not all vanish. A common subexpression alone fails the return requirement.

| Procedure after common reduction | Nonconstant successes | Sum of median seconds |
|---|---:|---:|
| Single monomial | 2 | 0.142 |
| Conventional leading-power extraction | 19 | 0.125 |
| Derivative-guided kernel | 19 | 0.458 |

Common reduction took 0.327 s as a sum of medians. Three cyclic runs. Linear rank calculation and verification are included in the arms. The full process took 3.46 s with peak RSS 52,040 KiB, including input loading and serialisation after imports. Input design, source generation, proofs and separate audit are outside those arm costs. In three variables the kernel has at most 34 unknown coefficients at degree four. In n variables the number is binomial(n+d,d)−1. Coefficient expansion can dominate both searches. Exact rationals are used and no per-operation bit maximum was recorded. The conventional method won on runtime and matched coverage.

## 5. Follow-up and more difficult controls

The later study was frozen after observing the primary cases. With d=5, the extraction method returned x⁵+y for A9 and B9. Their primary misses remain in the log.

Eight further pairs were constructed from explicit mathematical definitions. These are researcher-selected transfer examples. Both full searches agreed.

| Definition | Result |
|---|---|
| Fourth and sixth power traces of [[x,y],[z,−x]] | x²+yz |
| Fourth and sixth power traces of the cross-product matrix of (x,y,z) | x²+y²+z² |
| Fourth and sixth power traces of [[x,−1],[1,0]] | x |
| Laplacians of the third and fourth powers of squared radius | x²+y²+z² |
| Trace of the square and determinant of a general symmetric 2×2 matrix | Independent gradients |
| Second and third power sums of the three pairwise sums | Independent gradients |
| Sum of squared differences and product of cyclic differences | Independent gradients |
| Real and imaginary parts of (x+iy)² | Independent gradients |

The first result also follows immediately by squaring the traceless matrix, which gives (x²+yz) times the identity. In the radial example squared radius was used in constructing the source, a particularly direct source of prior structure. Combined follow-up computation took 0.131 s in a single pass after constructing the expressions. The script uses both full searches for eight cases and root extraction for two repairs.

### Resolving the three primary unknowns by hand

**Variable slack.** Restrict x=1 in variable_slack. The total slack becomes 2 and the forced nonconstant parts on that plane are y and z. Their gradients on the plane are independent. A scalar polynomial measurement in space would restrict to a scalar polynomial on the plane, which is impossible. The direct vector (xy,z) satisfies the full system. This derives an obstruction by deliberately restricting to a subset where the original failed reduction becomes exact.

**Partial dependence.** In partial the first output must equal xy and the second must dominate z. If P(h)=xy then P is nonconstant and h must be independent of z, by taking degree in z. No function of that h can dominate all z for fixed x,y. The same direct vector works.

**Free upper estimates.** In free the requirements are u≥xy and v≥z. Choose h=1+x²y²+z² and return (h,h). The inequality 1+t²≥t proves both simultaneously. A constant cannot work on all of real space. More generally, to dominate finitely many polynomials fᵢ simultaneously one measurement 1+Σfᵢ² suffices. It may be more expensive than evaluating all fᵢ. This example tests the distinction between recovering underlying quantities and satisfying the actual return inequalities. The three arguments here were supplied after the run.

## 6. Audit and research implications

The separate checker solves for the forced part with the least-squares left inverse, differentiates independently and lower-bounds linear rank by evaluating at six fixed points. Every direction left in the sampled kernel is tested symbolically on the full gradient matrix to certify the upper bound. It substituted 50 returned nonconstant certificates into the original inequalities, checked three constant certificates and verified eight nonzero-minor obstructions in 2.49 seconds. This includes repeated methods and follow-ups, not 61 independent tasks. The impossibility from negative slack was checked separately. A symbolic identity is exact on the specified domain. The implementation uses shared SymPy arithmetic and the check is internal.

The general argument draws on [polyhedral projection via nonnegative dependencies](https://personal.lse.ac.uk/Zambelli/papers/IPsurveyAussois.pdf), the [literature on generative polynomials](https://www.heldermann-verlag.de/jlt/jlt16/petrala2e.pdf) and existing [multivariate polynomial decomposition research](https://link.springer.com/article/10.1007/s11786-025-00621-5). These are context for the methods. No priority claim is made. The derivations above state the exact scope used here.

V29 searched for measurements that coordinate several bounds. V30 lets the bounds themselves force a space of functions and then tests whether a simpler function generates it. The free case exposes the limitation. Once the inequalities leave genuine freedom, recovering all original quantities can waste information. The next research question is to derive the cheapest sufficient functions directly from inequalities with variable slack, including cases where dominance, cancellation and exact recovery compete. The current checkpoint leaves general reasoning amplification open.
