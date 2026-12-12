# Shape of a Problem · V67 | Which jumps force a progression?

Internal proofs · 12 December 2026 · No priority claim

The starting point is [IMO 2023 Day 1, P3](https://www.imo-official.org/assets/documents/problems/2023/2023_eng.pdf). The original uses the next k terms. Here the recurrence may skip arbitrarily many positions. The choice of jumps determines precisely which differences can be controlled. The arithmetic progression theorem, the obstruction and its constructive repair are separate claims.

## 1 · Classification

Let J be a finite set of k≥2 distinct positive integers, g=gcd(J), and L={j/g : j∈J}. Let a₁,a₂,… be positive integers satisfying

    P(aₙ) = ∏_{j∈J} aₙ₊ⱼ      for every n≥1,

where P is monic of degree k with nonnegative integer coefficients.

**Theorem A.** There are arbitrary positive integers A₁,…,A_g and a common nonnegative integer d such that

    a_{r+tg} = Aᵣ + t d       (1≤r≤g, t≥0),
    P(X) = ∏_{ℓ∈L} (X+ℓd).

Every such choice works. In particular the jump sets forcing the entire sequence to be arithmetic for all admissible P are exactly those of gcd one.

**Examples.** The jumps {2,3} omit the immediate successor but still force a single arithmetic progression. The jumps {2,4} allow the sequence 1,4,3,6,5,8,…, given by n on odd indices and n+2 on even indices. Each strand advances by 2, so P(X)=(X+2)(X+4). For arbitrary g>1 choose different constant strands with P=Xᵏ. None of these counterexamples needs a failure of the equation at a boundary index.

## 2 · The exact obstruction and a finite certificate

Consider one jump set J before splitting, put m=max J, and use the integer polynomial

    F(z) = Σ_{j∈J} (1+z+⋯+z^(j−1)).
    (z−1)F(z) = Σ_{j∈J} (z^j−1).

This is the weight pattern obtained by asking for the sum of jump differences in terms of consecutive differences. Write ||·||₁ for the sum of absolute polynomial coefficients.

**Theorem B.** There is an integer polynomial H and positive integer D with

    ||D−F H||₁ < D

if and only if gcd(J)=1. In the positive case a constructive bound is deg H ≤ m(2m−3)+1 with D ≤ k(2k)^(2m−2). No minimality is asserted.

**Obstruction.** If g>1 then a nontrivial g-th root of unity ζ satisfies F(ζ)=0. Evaluating the remainder at ζ gives D, impossible under the strict norm bound. In sequence terms, any g-periodic list x can take different values in different residue classes, yet every jump difference vanishes. Its one-step differences can be nonzero. This defeats any inference of adjacent differences from these jump observations alone.

**Construction by addition, shifting and cancellation.** Suppose g=1. Put B=k+Σ z^j. Its support describes making one allowed jump or staying in place. Modulo m every residue can be reached by repeated jumps, since the residues generate the group and in a finite group negative multiples can be replaced by nonnegative ones. A shortest path to any residue has no repeated vertex, hence at most m−1 steps. For each residue choose the corresponding nonnegative integer sum bᵣ. It is at most (m−1)² since a shortest path does not use a jump of m.

Set a=max bᵣ. Every integer in [a,a+m−1] is its matching bᵣ plus at most m−1 copies of m, because a+m−1 ≤ m(m−1). With stays allowed, B^t has a positive coefficient at each of those m places for t=2m−2. One can stop earlier at any such block.

Now 2k−B=(1−z)F. By difference of powers,

    G=(1−z) Σ_{i=0}^{t−1} (2k)^(t−1−i) B^i,
    F G=(2k)^t−B^t.
    D=k(2k)^t,     H=kG+z^a,     D−F H=k B^t−z^a F.

Each coefficient of F is at most k. The covered block therefore makes the residual coefficientwise nonnegative. Its norm equals its value at one, D−F(1)<D. The degree bound follows from deg G≤m(t−1)+1 and a≤(m−1)². The proof gives an elementary construction for every jump set. It does not require computing complex roots in the positive case.

**How the witness specifies the repair.** The observations cannot compare phases modulo g. Restrict to one phase at a time and divide every jump by g. On each strand Theorem B now applies. More precisely, knowing all jump differences determines an h-step difference for arbitrary sequences exactly when g divides h. Necessity follows from phase indicators. For sufficiency, two inputs with identical jump differences differ by a sequence with every j∈J a period. Differences of two positive periods are periods on the one-sided sequence, since x_{n+p−q}=x_{n+p}=x_n for p>q. Euclid's algorithm gives period g. Thus g is the least positive universally identifiable displacement.

## 3 · What the certificate proves

Write E for the forward shift. If w has at most polynomial growth and F(E)w=b is bounded, then

    |wₙ| ≤ [ ||H||₁ / (D−||D−FH||₁) ] sup_{s≥n} |bₛ|.

Indeed with R=D−FH, w=D⁻¹H(E)b+D⁻¹R(E)w. Substitute this identity T times. The accumulated b terms are bounded by the geometric series of ratio ρ=||R||₁/D<1. The final term is at most ρ^T times the maximum of |w| between n and n+T deg R, tending to zero. If R=0 the first substitution already suffices. The growth hypothesis matters. A homogeneous recurrence can have exponentially growing solutions.

Example from the search for {2,3} gives F=2+2z+z², H=4−4z+2z², D=8. Direct multiplication gives FH=8+2z⁴, so the multiplier in the estimate is 10/6. The certificate works for **every** input meeting the growth and boundedness conditions. The emitted polynomial has a wider domain than the sequence that motivated it.

## 4 · Proof of Theorem A

First let g=1. Put xₙ=log aₙ and Y=F(E)x. Then

    Yₙ₊₁−Yₙ = bₙ = log(P(aₙ)/aₙᵏ).
    0 ≤ bₙ ≤ C/aₙ,     C=sum of all lower coefficients.

The inequality uses aₙ≥1 and log(1+t)≤t for t≥0. Since Y has bounded increments and nonnegative terms with Yₙ≥kxₙ, x has at most linear growth. Apply section 3 to w=(E−1)x. We get bounded adjacent log differences, say |wₙ|≤B. For W=F(1)=Σ j, the positive weighted average Yₙ/W differs from xₙ by at most mB. Consequently xₛ≥xₙ−2mB for all s≥n, by monotonicity of Y. The same certificate now yields

    |wₙ| ≤ [ ||H||₁ / (D−||D−FH||₁) ] C exp(2mB)/aₙ.

Multiplying |exp(wₙ)−1|≤exp(B)|wₙ| by aₙ gives bounded adjacent differences of the original integers. The second use needs no new polynomial. The improvement comes from a stronger bound on the same input b.

If a is bounded, a positive lower coefficient would force b uniformly positive and Y unbounded. Thus P=Xᵏ, and section 3 gives w=0. Otherwise Y tends to infinity and hence so does aₙ. Set tⱼ=aₙ₊ⱼ−aₙ for j∈J. These integer offsets are uniformly bounded by the adjacent difference bound. Expanding the two monic products at X=aₙ gives, with c the coefficient of X^(k−1) in P,

    Σ tⱼ = c + O(1/aₙ).

The bound on all lower-order coefficients is uniform because the tuples are bounded. The integer sum must therefore equal c throughout a tail. In operator form F(E)(E−1)a=c on that tail. Apply section 3 to (E−1)a−c/W there. The right side is zero. The differences are bounded, so they equal d=c/W, a positive integer. This third use recovers order even when 1 is absent from J.

The infinitely many different tail values give P(X)=∏(X+jd) identically. To push back one step, let u be the first known term of the progression. The required product at the preceding index equals ∏(u+(j−1)d). If u≤d it is at most P(0), impossible since P is strictly increasing on nonnegative arguments and the previous term is positive. Otherwise u−d is the unique positive preimage. Iterate to the start.

For general g the recurrence separates exactly into g copies with jump set L. They use the same P. The second leading coefficient c fixes every difference d=c/(Σ ℓ), including zero. Thus initial values may differ freely while the step must agree. Substitution proves the converse.

## 5 · Allowing signed lower coefficients

**Additional internal corollary.** Keep the terms positive integers and the polynomial monic with integer coefficients, allowing either sign below the leading term. For any J, an unbounded solution still has exactly the form in Theorem A with d>0. Every bounded solution is eventually periodic, and need not be arithmetic.

For gcd one, b is bounded in absolute value. At large positive integers its magnitude is O(1/aₙ) by the leading term, and small values attained have P(aₙ)>0. Thus x has at most linear growth, section 3 still bounds its adjacent differences, and |Yₙ/W−xₙ|≤mB. If P=Xᵏ the homogeneous conclusion is unchanged. Otherwise b has a fixed strict sign once Y is sufficiently high, since then a is large. If that sign is negative, Y cannot be unbounded above. Above the threshold it decreases and crossings from below have bounded overshoot. If it is positive and a is unbounded, eventually Y crosses the threshold and increases thereafter, tending to infinity. Apply the second and third estimates on this tail, using |bₙ|≤C'/aₙ. The resulting polynomial identity has positive shifts, so the backward argument is valid. In the split case one unbounded strand forces this same polynomial on every strand and excludes bounded ones by section 4.

For a bounded solution, a block of length m determines the next term by division using the earliest entry and the other factors. There are finitely many possible blocks, so a repetition forces eventual periodicity. For example at jumps {1,2} the alternating sequence 1,2,1,2,… satisfies P(X)=X²−3X+4. This corollary leaves classification of all possible bounded cycles open and does not address zero or negative sequence entries.

## 6 · Weighted divisor boundary from P1

Take a composite n with smallest prime factor p. For every index i with two following divisors require dᵢ | a dᵢ₊₁ + b dᵢ₊₂ with integer a,b and the full sorted divisor list. For fixed p the implication that n is a prime power holds **uniformly over n** precisely when p does not divide a.

If q is the next prime factor, all divisors below it are 1,p,…,p^h for some h≥1. Reciprocal reversal at n/q requires p^h | q(a+bp), impossible when p does not divide a. All prime powers pass. If p divides a, every n=pq with prime q>p passes, as its only nontrivial test is p | aq+bpq. Thus a=2,b=−3 works on odd inputs and has even counterexamples such as 6.

The reverse scan fails on its h-th test since the earlier reversed tests involve only powers of p in their denominators. A forward scan including the divisor 1 needs at least h tests, as any triple wholly in the initial powers passes. Omitting 1 lowers this lower bound to h−1. That single redundant operation can reverse a cost comparison. These statements concern the non-prime-power case with p not dividing a.
