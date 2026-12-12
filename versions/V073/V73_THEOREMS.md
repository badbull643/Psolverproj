# V73 · From an impossible question to a useful operation

Internal proofs · 12 December 2026 · [Report](V73_RESEARCH_REPORT.md) · [Prior methods](SOURCES.md)

We work over the binary field. Addition means XOR. Every visible input is a vector x of p bits. For each output i let Aᵢ be the set of readings where i is safe under **every** compatible hidden situation. An impossible observation can admit every output vacuously. The formulas below apply to arbitrary finite restrictions of the cube. Zero and one in a decision are branch labels. They do not indicate whether a candidate is correct.

## 1 · Which information is necessary?

If some x has no allowed output, no function of x can solve the task. If every x admits an output but no two Aᵢ cover the domain, at least three distinct outputs are necessary. Check constants separately. For a covering pair i,j set F to their symmetric difference. On F a binary question must give 0 when only i works and 1 when only j works. Call that forced bit y. All other rows are free. This is necessary and sufficient by inspecting each row. Swapping labels is just complementation. Failure of one pair says nothing by itself about another.

Let X have rows (x,1) for x in F. Let W be a basis of the combinations of rows summing to zero. A question of the form affine + g works **if and only if**, for every w in W,

$$
  \sum_{x\in w} g(x) = \sum_{x\in w} y(x).
$$

Indeed we need Xc = y + g. The image of X equals the orthogonal complement of the left nullspace, by containment and rank. The row reduction in search.py records each dependence with a fresh final row, giving independence and the required count |F| − rank X. An odd right-hand side rules out every affine fit. Zero right-hand sides matter too. On the three-bit selector, x·a repairs the four rows with b=0 after adding a. It fails when x=b=1 and no affine correction can supply the missing x·b interaction.

## 2 · What move can repair it?

A two-input table h has the unique form

$$
 h(s,t)=d+es+ft+\delta st,\qquad
 \delta=h(0,0)+h(0,1)+h(1,0)+h(1,1).
$$

Substitution of the four inputs proves the formula. With parity arguments and a free affine correction only the product term matters. All eight odd-weight tables are interchangeable here. For a dependence w define

$$
 M_w=\sum_{x\in w}xx^\top,\qquad r_w=\sum_{x\in w}y(x).
$$

Its diagonal is zero since the coordinates cancel. A single nonlinear gate on parities u and v succeeds after correction exactly when

$$
 u^\top M_w v=r_w \quad \text{for every basis dependence }w.
$$

This follows by expanding the product and applying §1. An odd witness with zero matrix excludes **every sum** of products of parities plus affine terms. Otherwise some off-diagonal entry is one. On that pair of coordinates all four patterns occur an odd number of times within the witness, since each marginal and the total are even. Enumerating the 16 tables therefore retains precisely the odd-weight ones. For each possible u the equations are linear in v. Solve them and recover the correction by §1. The zero argument or two equal arguments add only an affine term. A direct competitor fixes u and solves for v and c together without forming W. These are two eliminations of the same system.

One odd witness need not reveal impossibility at degree two. For a cubic on three bits, the entire cube sums every degree-two monomial to zero while the cubic sums to one. A smaller affine contradiction may nevertheless admit a product. A complete test for sums of products augments X by all square-free pairs and seeks an odd dependence in this enlarged matrix.

## 3 · When is another question equivalent?

**Proposition.** With at most two fixed output labels and unrestricted parity arguments, one binary gate with affine correction has exactly the power of a parity decision tree of depth at most two. This equivalence includes partial requirements and varying admissible sets.

For q=L+UV, ask U. On the zero branch return L, on the one branch L+V. Each affine answer is a parity query with leaf order handling its constant, or just a leaf. Conversely let the root be U and the two child answers L and R, both affine. The tree computes L+U(L+R). Absorb any constant part of L+R times U into the linear correction. This proof preserves the function on the whole cube, hence any restricted requirements. A tree with unbounded choice of leaf labels can output the ordered pair of its two input bits. No two-label plan can do this.

**Sharp read bound.** Charge each distinct original bit used on a path once, including the root. A fixed formula is charged its whole support. For a task admitting a nonlinear solution but no affine one, let K be the minimum worst-path cost of a two-level tree restricted to one pair, and S the minimum fixed formula cost, allowing choice of the pair in both minima. Then

$$K\le S\le 2K-1.$$

The simulation of a formula never reads outside its support. In an optimal tree, the two paths through the child questions share the nonempty support of the root. Their union costs at most 2K−1, and the fixed simulation uses only that union. A root with no real split could be removed. For sharpness let one selector bit choose which of two disjoint blocks of K−1 bits to XOR, for K≥2. The tree costs at most K. Every bit can affect the answer, so every fixed formula costs at least 2K−1. The inequalities force equality at both stated optima. A product of two individual bits attains K=S=2. Prices here concern fixed supports and parity paths. A short-circuit evaluator of a fixed expression can itself be adaptive.

## 4 · Counting products

For a square-free quadratic q let B have its cross-term coefficients off the diagonal, symmetrically, with diagonal zero. Equivalently its bilinear form is q(x+y)+q(x)+q(y)+q(0). Each product of parities contributes uvᵀ+vuᵀ of rank at most two. Consequently the least number of products in a **sum of products of linear forms plus affine terms** is rank(B)/2.

For sufficiency, choose Bᵢⱼ=1 and take u,v to be columns i,j. Subtract uvᵀ+vuᵀ, cancelling those two columns and rows. This is the residual after eliminating the invertible two-by-two pivot with off-diagonal ones, so the rank drops by exactly two. Repeat to zero. The remaining polynomial is affine. An overlap of u and v contributes a diagonal linear term since each bit squares to itself. This gives the factor reconstruction used by control.py. These are standard binary quadratic form arguments.

For partial requirements, minimise the rank over **all** interpolating completions and all viable pairs. Rank four for one interpolant alone does not rule out rank two for another. In [exception.json](exception.json) on bits a,b,c,d, the forced rows allow both b+d+1+ac+ad+bc and a+b+d+1+(a+c)(a+d). The recorded coefficient masks determine the polynomials.

## 5 · What evidence survives a change of operations?

For one output, consider the set of rows denying it. To prove a plan never gives that output there, its indicator must vanish on that set. If the indicator has degree at most d, select rows spanning the evaluations of square-free monomials through degree d, including the constant. Vanishing on the basis implies vanishing throughout by linearity in coefficients. Leaving the span incomplete admits a polynomial separating an omitted evaluation by elementary duality. Thus the basis size is exactly necessary for arbitrary degree-d indicators tested on a subset of these rows. It is an upper bound for a narrower grammar. Constraints on other outputs can also reduce the joint requirement.

A degree-one basis can always be extended to a degree-two basis because its independent rows remain independent after appending columns. Each extra row cancels against a combination of old rows in degree one. The new information is precisely its residual pair-product vector. Keep independent residuals. The needed increment for arbitrary quadratics equals the difference of the two ranks. On 00, 01, 10 the product vanishes. On 11 it does not. A degree-one basis misses this. Tree leaf indicators multiply at most two affine literals, and summing disjoint leaf indicators gives each output indicator. Thus degree two suffices for both methods.

**Four-bit separation.** On all 16 inputs, to certify that an unknown one-gate indicator vanishes everywhere by testing zero values, exactly ten evaluations suffice in the worst case. Arbitrary quadratics need eleven. Take the ten zeros of ab+cd. Their degree-two rows have rank ten, as checked in extra_check.py or by using zero, the four units, the four pairs other than ab and cd, and the all-ones row. The only nonzero quadratic vanishing there is ab+cd, of rank four. A one-gate indicator cannot equal it.

For the lower bound suppose nine points suffice. At least two independent quadratics vanish there since the coefficient dimension is eleven. All three nonzero members of their span would have polar rank four, else §4 gives a one-gate false pass. For a rank-four form f, the sum of signed values (−1)^f has magnitude four. Squaring and grouping pairs by difference h gives zero for h≠0 because the derivative is nonconstant affine by nonsingularity. For h=0 the contribution is 16. Therefore two such independent forms with rank-four sum have at most (16+4+4+4)/4=7 common zeros by expanding the product of their zero indicators. This contradicts nine. Any smaller sufficient set could be extended to nine. The computation separately exhausts all 11,440 nine-subsets. This concerns a single output being denied on the whole cube, with unrestricted gate arguments. It is not a lower bound on every task.

## 6 · Limits

The algebra describes the next missing information within a supplied binary language. It leaves open how to choose the initial encoding, which other operation families to admit, and which counterexample to pursue first. No optimality is asserted for general circuits with intermediate products, arbitrary questioning, or external acquisition costs. See the [claim ledger](CLAIM_LEDGER.tsv).
