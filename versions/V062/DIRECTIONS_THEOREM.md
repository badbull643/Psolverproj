# V62 · How complicated must the weights be?

12 December 2026 · Internal proof, developed after the first experimental examples. No claim of priority.

## Precise statement

Let \(n\ge2\) and let p be its smallest prime divisor. Write \(q=p^{v_p(n)}\) for the full power of p dividing n. Work on pairs \((x,y)\) modulo n. Require that a selection of n points use each value of x once and each value of \(y+a x\) once for every slope \(a\in S\). Assume all differences of distinct slopes are units modulo n. Then the slopes are distinct modulo p, so \(|S|\le p\).

An **additive modular certificate** assigns a residue \(f_j(t)\) modulo \(m\ge2\) to each value t of each required direction j. For every point, the weights of its incident lines must sum to zero. The sum of the weights on all the lines must be nonzero. A transversal would give those two totals equal. We make no regularity or polynomial assumption about the weights.

**Theorem.**

1. If \(|S|<p\), a selection exists, even one of the form \(y=bx\).
2. If \(|S|=p\), no selection exists. The least possible modulus of an additive modular certificate is exactly q. More precisely, a modulus m admits a certificate if and only if q divides m.
3. In this latter case every direction in every such certificate has exact cyclic finite-difference degree \(p-1\). This means \(\Delta^p f_j=0\) and \(\Delta^{p-1} f_j\ne0\), where \(\Delta f(t)=f(t+1)-f(t)\) modulo m. Both input and output wrap. Degree here describes the weight function along the original cyclic line labels. It is not a lower bound on computation, description length or the degree of arbitrary proofs.

The first two examples explain a change of representation. Two slopes at even n give the cyclic Latin transversal problem with slopes 0 and 1. Three slopes 0, 1, −1 at odd n divisible by three give toroidal queens, with one direction possibly reversed. Every smaller collection obtained by deleting a slope is feasible. Even a single additional family of obligations can change the kind of proof required.

## A. An explicit cover below the threshold

For each prime r dividing n, fewer than r residues are forbidden for b by the conditions \(b\ne-a\bmod r\). Select an allowed residue for every r and combine them by the Chinese remainder theorem. Then \(b+a\) is a unit modulo n for every required slope. Taking \((t,bt)\) for all t uses each x and each \((b+a)t\) exactly once. This proof uses the number of required slopes. It does not need the pairwise unit condition.

## B. A construction at the threshold

For the p distinct slopes define, in the ring of residues modulo q,

\[
w_a=\left(\prod_{b\in S,\ b\ne a}(a-b)\right)^{-1}.
\]

All denominators are units. Interpolating a polynomial of degree at most p−1 at the p slopes, its leading coefficient is the sum of the values multiplied by \(w_a\). This works over the ring because the Vandermonde determinant is a unit. Applied to the constant polynomial it gives \(\sum_a w_a=0\). Applied to \((y+Tx)^{p-1}\) as a polynomial in T it gives

\[
\sum_a w_a(y+a x)^{p-1}=x^{p-1}\pmod q.
\]

Thus use \(f_\infty(t)=-t^{p-1}\) for the x direction and \(f_a(t)=w_at^{p-1}\) for the others. These are well-defined because q divides n. Each point contributes zero. Across all required lines the total is \(-\sum_{t=0}^{n-1}t^{p-1}\), which is nonzero modulo q.

To check the last step, at p=2 the sum is \(n(n-1)/2\) and its 2-adic valuation is exactly \(v_2(n)-1\). At odd p, the sum of \((p-1)\)st powers over one block of p is −1 modulo p by Fermat's little theorem. For \(e\ge2\) group a block of \(p^e\) as \(s+jp^{e-1}\) with \(0\le s<p^{e-1}\) and \(0\le j<p\). In the expansion, all terms of order two or more in \(p^{e-1}\) vanish modulo \(p^e\). The first-order terms sum to zero modulo \(p^e\) since p divides \(\sum j\). The block sum is p times the preceding block sum modulo \(p^e\), hence \(-p^{e-1}\) modulo \(p^e\). There are n/q blocks, a number prime to p. This proves the obstruction. Scaling the weights by m/q embeds it into any modulus divisible by q.

## C. What cancellation forces on arbitrary weights

Let \(L_i\) denote one of the p+1 projections. Every pair \((L_i,L_j)\) is an invertible coordinate change over the residues modulo n, by the unit assumption. Let the pointwise identity be \(\sum_i f_i(L_i)=0\).

Fix i. For each of the p other directions j there is a translation vector \(v_j\) with \(L_j(v_j)=0\) and \(L_i(v_j)=1\). Subtract the original identity from the one translated by \(v_j\), successively for all j. These differences commute. Each operation kills the summand constant along that translation. The only remaining term is \(\Delta^p f_i(L_i)\), so it vanishes identically.

This argument works more generally with projections of an abelian group when each pair is jointly onto. Given k directions, arbitrary increments can be chosen in the retained coordinate. Every mixed difference of order k−1 of the retained weight then vanishes. This is the part of the argument independent of cyclic arithmetic.

## D. Why a smaller modulus cannot work

Subtract each \(f_i(0)\). The constants sum to zero by evaluating at the origin. Neither the pointwise condition nor the grand total changes. For each normalised sequence, the finite difference identity gives the Newton expansion on integer representatives

\[
 f(t)=\sum_{j=1}^{p-1} c_j {t\choose j},\qquad c_j=\Delta^j f(0)\quad\bmod m .
\]

This follows from the binomial expansion of the shift \((1+\Delta)^t\). It uses integer binomial coefficients and requires no division in the output ring.

Periodicity gives \(\Delta^j f(n)=\Delta^j f(0)\) for every j. For \(1\le l<p\), n divides \({n\choose l}\) because \(l!\) is coprime to n. Applying the shift identity at n to \(\Delta^{p-2}f,\Delta^{p-3}f,\ldots,f\) in descending order proves \(n c_j=0\) for every \(j\ge1\). At each stage the first term is n times the next coefficient and higher terms vanish by earlier stages.

The sum of each weight over a period is \(\sum_j c_j{n\choose j+1}\). All terms except possibly the last vanish, leaving \(c_{p-1}{n\choose p}\). The integer \({n\choose p}\) is divisible by n/p because \({n\choose p}=(n/p){n-1\choose p-1}\). Each coefficient has additive order dividing both n and m. If q does not divide m, then \(\gcd(n,m)\) divides n/p, so even this last contribution vanishes. That contradicts the required total. This proves the exact modulus threshold.

## E. Why every direction needs the top degree

A nonzero total requires at least one direction with nonzero \((p-1)\)st difference, by section D. Suppose another direction has zero \((p-1)\)st difference. Keep these two terms and kill each of the other p−1 summands with one translation as in section C, choosing step one in the first direction. The second term also disappears because each cyclic difference of arbitrary step h is a multiple of the one-step difference operator. Explicitly, for a nonnegative representative h and shift T, \(T^h-1=(T-1)(1+\cdots+T^{h-1})\), with the zero step giving zero. We are left with a nonzero \((p-1)\)st difference equal to zero. This contradiction proves the claim. ∎

## Scope and checks

The proof establishes necessity inside the additive modular language. It permits arbitrary coefficient tables and arbitrary composite moduli. It does not cover alternative encodings, direct counting arguments, branching, inequality proofs or other proof systems. Under an arbitrary permutation of the line names the displayed sequence may cease to look polynomial. The abstract certificate survives. The finite-difference conclusion uses the cyclic ordering recovered for interpretation.

The follow-up code checks the explicit construction and a reduced cover for one slope set at each n from 2 through 80, then runs anonymous incidence elimination separately for six examples. It exhausts every weight table up to removable constants for six small size/modulus pairs. These checks support, and are distinct from, the proof above.

Classical context includes [Latin transversals and complete mappings](https://www.sciencedirect.com/science/article/pii/S0001870822002390), [the toroidal queens problem](https://arxiv.org/abs/2109.08083) and [Knut Vik designs](https://www.sciencedirect.com/science/article/abs/pii/0378375877900131). The operation of isolating functions of projections has analogues in [work on sums of ridge functions](https://pinkus.net.technion.ac.il/files/2021/02/buhpinadvances.pdf). These references provide context. We give our own argument for the exact combined threshold and do not assert that it is new to the literature.
