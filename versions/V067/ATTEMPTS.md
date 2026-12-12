# V67 · First proofs before solution comparison

Source for the three tasks is the [official English paper, first page](https://www.imo-official.org/assets/documents/problems/2023/2023_eng.pdf). The descriptions below use our notation and abbreviate the statements. This is a manual mathematical exercise. The selection was recorded before accessing the paper. A search for the PDF returned titles of resources including solutions. Only catalogue information from that search was displayed. The IMO statements were retrieved through the official index. No solution text was consulted for these proofs. The questions are public, the first in particular feels familiar, and prior model exposure is unknown. These are completed mathematical arguments for subsequent audit, not competition scores or an automated discovery log.

## P1 · Recover an ordering from divisibility

For composite n let 1=d₁<…<dᵣ=n be all divisors. Require each dᵢ through index r−2 to divide the sum of its next two neighbours. Determine n.

A forward step gives little information at 1. Even the prefix (1,2,3,5) passes its two tests, though it includes different primes. This is a prefix of the divisors of 30. The prefix does not specify the remaining tests. A forward guess that any two primes immediately break the test at the smaller one therefore fails.

**Construction.** Reverse the ordered list using dᵢ dᵣ₊₁₋ᵢ=n. Divide the reversed test by its tested divisor. For 3≤j≤r the number

    dⱼ / dⱼ₋₁ + dⱼ / dⱼ₋₂

must be integral. Set p=d₂, the least prime factor. If dⱼ₋₁=p^(j−2) and dⱼ₋₂=p^(j−3), integrality says p^(j−2) divides (1+p)dⱼ. Cancelling gives p^(j−2) | dⱼ. The index j exists, hence n exceeds the preceding power. If n contains the next power then dⱼ cannot exceed it. We must also exclude the case where it does not.

**First departure argument.** If n has another prime q, choose the smallest such q. Every divisor below q is a power of p. There are at least two such divisors. The divisor q is exactly the first non-power, since any non-power has a prime factor at least q. Apply the previous step at that index. It forces p | q, impossible. All composite prime powers pass since successive ratios are p. This argument avoids the missing existence assumption in a naive induction.

**Scope.** Reciprocal pairing is given by the structure of all divisors. The failed prefix only refutes a local inference. It does not establish a lower bound for all forward methods.

## P2 · Eliminate an unknown point before finding a tangent

Use the official labels. The triangle is acute with AB<AC. S is the midpoint of the BC arc through A. The altitude from A meets BS at D and the original circle again at E. A parallel to BC through D meets BE at L. The circles ABC and BDL share B,P. The task is to put the tangent at P through the intersection of BS with the internal A-bisector.

The tangent condition needs a point on BS. Construct it first from the other requirement. Work in perpendicular coordinates B=(0,0), C=(1,0), A above the axis. Write S=(1/2,s/2) and let T be the other arc midpoint. The circumcircle has equation X²+Y²=X+uY with u=(s²−1)/(2s), T=(1/2,−1/(2s)). Indeed the upper midpoint lies on the arc through A, and the vertical line at 1/2 intersects in two roots of product −1/4. Acuteness gives s>1 since the centre lies above BC. AT is the internal bisector by the equal arcs.

Write A=(x,a), E=(x,−tx). The foot lies in BC so x>0 and the other root is negative, t>0. Thus

    x=(1−ut)/(1+t²),     a=u+tx,     D=(x,sx),     L=(−sx/t,sx).

Since AB<AC, x<1/2. Now 1−2x=(s+t)(st−1)/(s(1+t²)), so st>1. Also a−sx=(s²+1)(st−1)/(2s(1+t²))>0. Solving AT ∩ BS gives

    Q=(q,sq),    q=(x+sa)/(1+s²+2s(a−sx))=1/(2st).

The second circle has equation X²+Y²=VX+WY, where V=x(1−s/t), W=x(s+1/t), by substitution of D,L. They are distinct since D lies strictly between E and A. Subtraction gives a line through B. An initial slope parametrisation needs an exception for a vertical chord. Instead take the direction

    M=1−su t²,     N=s(1+t²)−s(s−u)t,     K=M+uN,     H=M²+N².

Direct expansion gives (V−1)M+(W−u)N=0 and K=(1+s²)(1−ut)/2>0. Thus H>0 and P=(K/H)(M,N) lies on both circles and differs from B. The tangent at P contains Q precisely when

    2 Q·P − (V,W)·Q = |P|².

Since V+sW=x(1+s²), this is equivalent to

    2(M+sN)K − x(1+s²)H = 2st K².

Substitution and cancellation verify the identity. The line BS is a secant through B and D, so it cannot coincide with the tangent. Also q−x=(st−1)²/(2st(1+t²))>0.

**Check and error record.** algebra.py verifies the rational identities exactly. The first transcription of the direction omitted s in both terms involving u or s−u, and failed the radical-axis check. Corrected before locking. The slope calculation and these checks used symbolic algebra. This is conventional analytic geometry, with a helpful reversal of the target. No proof of a blocked geometry language emerged.

## P3 · An infinite product recurrence

For fixed k≥2 let P be monic of degree k with nonnegative integer coefficients. All terms aₙ are positive integers. Require P(aₙ) to equal the product of the next k terms at every index. We claim precisely aₙ=A+(n−1)d for positive integer A and integer d≥0, with P able to be chosen as the product of X+jd for 1≤j≤k.

The product forces at least one future value ≥aₙ, which does not order the block. For example with k=2 and P=X², current value 2 allows both (1,4) and (4,1) in one step. The continuation condition is essential. We need control of all adjacent differences.

Set xₙ=log aₙ≥0, E the forward shift, and

    bₙ=log(P(aₙ)/aₙᵏ),      0≤bₙ≤C/aₙ,     C=sum of lower coefficients.
    F(z)=k+(k−1)z+…+z^(k−1),     (z−1)F(z)=sum from j=1 to k of (zʲ−1).

Thus F(E)(E−1)x=b. The weighted sum Y=F(E)x is increasing in the weak sense with bounded increments, hence Yₙ=O(n) and xₙ=O(n).

**Auxiliary lemma.** All roots of F have modulus greater than one. Indeed a root in the closed disk would give sum zʲ=k, forcing every zʲ=1 and z=1, whereas F(1)>0. For any sequence w of at most polynomial growth with F(E)w=b bounded, one has

    |wₙ| ≤ L sup over m≥n of |bₘ|,

where L depends only on F. Expand 1/F(z)=sum hⱼ zʲ at zero. The coefficients decay exponentially by the radius of convergence (or geometric expansion of the linear factors). Apply this series in E to F(E)w. Absolute convergence against polynomial growth permits grouping. The product identity recovers w. Take L=sum |hⱼ|. In particular every polynomial-growth solution of F(E)w=0 vanishes.

Apply this to w=(E−1)x. First, w is bounded, say by B. For R=F(1) this gives |Yₙ/R−xₙ|≤kB. Since Y is nondecreasing, xₘ≥xₙ−2kB for all m≥n. Apply the same lemma again. Now |xₙ₊₁−xₙ|≤LC exp(2kB)/aₙ. Exponentiating using |exp(w)−1|≤exp(B)|w| shows that aₙ₊₁−aₙ is bounded.

If the sequence is bounded, Y is bounded. Any positive lower coefficient makes b uniformly positive on the finite range, impossible. Thus P=Xᵏ, b=0 and the lemma makes x constant. If unbounded then Y tends to infinity and the bounded distance implies aₙ tends to infinity.

For each n the k offsets aₙ₊ⱼ−aₙ form one of finitely many integer tuples. A tuple (t₁,…,tₖ) seen at arbitrarily large indices gives the polynomial identity P(X)=∏(X+tⱼ), by infinitely many different arguments. Discarding finitely occurring tuples leaves only such identities. Every tⱼ≥0 since P has no positive real root. The tail is nondecreasing by the first offset. Each tuple there is sorted, so the multiset determined by the polynomial fixes its order. Hence the first offset is a constant d. The tail determines P(X)=∏(X+jd) and P is strictly increasing at positive arguments. To extend backwards, the previous term must solve P(z)=∏(z₀+(j−1)d) for the current first tail term z₀. If z₀≤d, the right side is strictly below P(0) when d>0. Otherwise z₀−d is the unique positive solution. This proves the claim for the whole sequence. The displayed choice of P verifies the converse including constant sequences.

**Scope.** A supplied recurrence was converted into a shift operator using logarithms and cancellation. This construction uses substantial standard analysis. The equal one-step products above witness loss of order in that observation alone. They do not witness indistinguishability under the full infinite hypothesis. No part of the proof uses V66's oracle bound.
