# From an Olympiad prime gap to a counting argument

V63 · Post-comparison mathematical note · 12 December 2026

## A concrete claim

For a fixed polynomial \(F\in\mathbb Z[t]\) of degree \(d\ge2\), irreducible over the rationals, write \(P(m)\) for the largest prime factor of \(|m|\), with \(P(\pm1)=1\). For any real function \(1\le h(N)=o(\log N)\),

\[
\liminf_{N\to\infty}
\frac{1}{N}\#\{1\le n\le N:P(F(n))>Nh(N)\}
\ \ge\ 1-\frac1d .
\]

In particular, for \(n^2+1\) at least half the inputs in the lower-limit sense have a prime factor exceeding \(N\sqrt{\log N}\). This is a proportion statement about the first N integers. It is neither a bound for every n nor an exact limiting frequency.

This belongs to a classical line of work. [Maynard and Rudnick, Theorem 2.1, its remark and section 3](https://www.math.tau.ac.il/~rudnick/papers/Riv_Parma_12-1-2021_08.pdf) discuss the \(1-1/d\) lower bound with threshold n and positive density on the scale of \(n\log n\). The displayed threshold modification also follows by discarding the few inputs associated with intermediate primes. Our purpose is to give a self-contained route to the small-prime estimate using finite-dimensional linear algebra and double counting. The proof below does not invoke prime distribution in arithmetic progressions, Chebotarev or a prime ideal theorem. We make no claim of a new record or of priority for the method.

### Why a grid?

Consider \(t^2+1\). A prime p at which −1 has a root r turns each grid point \((u,v)\) into an answer \(u+rv\bmod p\). If two points agree, p divides the squared length of their difference. If an odd p gives two distinct roots and both answers agree, p divides both difference coordinates, so its square divides the squared length. Large classes of agreeing points cannot be created without using up divisibility in concrete nonzero integers.

A square of side about \(\sqrt X\) contains about X points and every squared distance is \(O(X)\). A one-dimensional list of X integers would give quadratic values of size \(O(X^2)\). Removing this factor of two in the logarithm is the key. For a higher-degree polynomial the matching object is a determinant of degree d in d coordinates. This is where the elementary operations of grouping, taking differences and preserving multiplicity interact.

## Proof

### 1 · A bound on simultaneous agreements

Let a be the nonzero leading coefficient of F. Replace F for the moment by the monic integer polynomial
\[
 G(t)=a^{d-1}F(t/a).
\]
It is irreducible over the rationals. Except at primes dividing a, scaling a root by a gives a bijection between roots of F and G modulo p. Write \(\rho(p)\) for the number of distinct roots of G.

Form the rational vector space \(\mathbb Q[t]/(G)\), with basis \(1,t,\ldots,t^{d-1}\). For an integer coefficient vector v let B be the corresponding polynomial of degree below d. The matrix of multiplication by B in this basis has integer entries linear in v, since reduction by monic G requires no denominators. Its determinant D(v) is a homogeneous integer polynomial of degree d. It is nonzero for every nonzero v because the quotient is a field and B is invertible there.

Fix p. For each distinct root r modulo p with \(B(r)=0\), evaluation at r is a left null vector of the multiplication matrix modulo p. Indeed every product by B evaluates to zero, even after reduction by G. The evaluation vectors \((1,r,\ldots,r^{d-1})\) are independent by the Vandermonde determinant. If k such roots vanish, the determinant is divisible by \(p^k\). To see the last step, extend the k vectors to a basis over the residue field, lift its rows to integers and multiply on the left. The new determinant has k rows divisible by p and the basis change has determinant prime to p.

This multiplicity is essential. If one counted each agreeing prime only once, one could not charge every root separately.

### 2 · Use the same differences for many primes

Let \(K=\lceil X^{1/d}\rceil\), let V be the grid \(\{0,\ldots,K-1\}^d\) and \(T=K^d\). Then \(X\le T\le 2^d X\) for \(X\ge1\). For distinct \(u,v\in V\), homogeneity gives
\[
 1\le |D(u-v)|\le C_F X .
\]

For each prime at most X and each of its roots r, evaluate the grid polynomials at r. If the p answer classes have sizes \(b_j\), the number of ordered pairs of distinct points in the same class is
\[
 \sum_j b_j(b_j-1)\ge T^2/p-T
\]
by Cauchy–Schwarz. Weight each such agreement by \(\log p\). By step 1, the total weight for one ordered pair over all primes and roots is at most \(\log |D(u-v)|\). Summing first by roots and then by pairs yields
\[
 T^2\sum_{p\le X}\frac{\rho(p)\log p}{p}
 - T\sum_{p\le X}\rho(p)\log p
 \ \le\ T(T-1)\log(C_F X).
\]

Here \(\rho(p)\le d\). The elementary bound \(\theta(X)=\sum_{p\le X}\log p\le 4X\log2\) follows by noting that primes between integer m and 2m, excluding m, divide \({2m\choose m}\le4^m\), then summing over powers of two and rounding X up. Consequently
\[
 \boxed{\displaystyle \sum_{p\le X}\frac{\rho(p)\log p}{p}\le \log X+O_F(1).}
\]
The finitely many primes dividing a contribute only a bounded adjustment when going back to F. For other primes we use the actual number of roots of F below.

### 3 · Charge all powers of small primes

Write \(L_N=\sum_{n\le N}\log|F(n)|\), with n starting at 1. Irreducibility excludes zero values. Since \(|F(n)|\) is between two fixed positive multiples of \(n^d\) for large n, elementary integral comparison gives \(L_N=dN\log N+O_F(N)\).

There are integer polynomials U,V and a nonzero integer R with \(UF+VF'=R\) by the Euclidean algorithm over the rationals and clearing denominators. Exclude primes dividing \(aR\) temporarily. A root modulo any other prime has nonzero derivative and exactly one lift to each successive prime power, by varying the next digit in Taylor's formula. Thus the number of n through N with \(p^j\mid F(n)\) is at most \(\rho(p)(N/p^j+1)\).

For completeness the exceptional primes cost only \(O_F(N)\). Fix one such p and let \(s=v_p(R)\). At any root modulo \(p^j\) with \(j>2s+1\), the derivative has valuation at most s. If two different such roots are equal modulo \(p^{s+1}\), write their difference as t. In the expansion of the difference of their F values, the term \(tF'\) has strictly smaller valuation than every higher-order term. Hence \(v_p(t)\ge j-s\). Within each class modulo \(p^{s+1}\) there are at most \(p^s\) possible roots modulo \(p^j\), giving a uniform bound \(p^{2s+1}\) valid also for smaller j. Summing \(O_F(N/p^j+1)\) over the \(O_F(\log N)\) relevant exponents proves the assertion.

For the good primes through N the geometric-series part of the charge is at most
\[
 N\sum_{p\le N,\ \mathrm{good}}\frac{\rho(p)\log p}{p-1}
 \le N\log N+O_F(N).
\]
Here the difference from denominator p is bounded using convergence of \(\sum_{m\ge2}(\log m)/(m(m-1))\). Each prime's rounding terms cost \(O_F(\log N)\), since \(j\log p\le \log\max_{n\le N}|F(n)|\). The same elementary bound on \(\theta\), applied above \(\sqrt N\) and with at most \(\sqrt N\) primes below it, shows \(\pi(N)=O(N/\log N)\). All rounding terms together cost \(O_F(N)\).

### 4 · The remainder must belong to many inputs

At least \((d-1)N\log N-O_F(N)\) of the total logarithm comes from primes above N. A single input can carry at most \(d\log N+O_F(1)\). Therefore at least \((1-1/d)N-O_F(N/\log N)\) inputs have a prime factor above N.

For \(N<p\le Nh(N)\), each prime divides at most d values among the first N once N exceeds the finite bad primes. This follows because the inputs are distinct modulo p. The number of affected inputs is at most \(d\,\pi(Nh(N))=o(N)\). Discarding even all of them proves the stated lower limit. ∎

A variant gives a positive proportion above \(c_d N\log N\). For example, for \(c_d=(1-1/d)/(8d)\), the number discarded between N and \(c_d N\log N\) is at most \(4d\,c_d(\log2)N\) using the bound on \(\theta\) and \(\log p>\log N\). This leaves more than half of the preceding lower proportion asymptotically. The constant is deliberately loose.

## Boundary and evidence

For \(G=t^2-1\), the determinant is \(u^2-v^2\) and vanishes on nonzero differences. There is no finite logarithm to charge on those pairs. In fact the factors \(n-1,n+1\) explain why an analogous large-prime conclusion need not hold. The zero at n=1 is omitted in that comparison.

The grid program used every residue root up to the grid size for five irreducible examples and the reducible control. Irreducibility of the quadratics follows from their roots, of \(t^3-2\) from the rational root test and of \(t^4+t+1\) by reduction modulo two. The latter has no linear factor and is not divisible by the only irreducible monic quadratic over that field, \(t^2+t+1\). The program checks grouped counting against direct pair tests and checks the entire product of prime charges divides each nonzero determinant. Computations illustrate the proof. They do not establish the limit.

**Context.** The two counting orders are related to [Gallagher's larger sieve as explained by Walsh](https://arxiv.org/abs/1105.1551). The last two stages are close in purpose to the product argument in Maynard and Rudnick. The [official 2008 shortlist, N6](https://www.imo-official.org/assets/documents/problems/2008/IMO2008SL.pdf) already points to the product of quadratic values. The d-dimensional determinant argument was developed in this follow-up. That attribution describes what was done here, not historical priority. No external review has been obtained.
