# The Shape of a Problem · V63

## Which intermediate objects actually mattered?

12 December 2026 · IMO 2008 Day 1 transfer, official comparison and exploratory mathematics

**Outcome.** All three written submissions survived internal review against the official solutions. They used ordinary mathematical methods. The first two overlap especially closely with the published arguments. The third reaches the required bound, while the official proof gives a stronger one. These were manual model-written attempts on public problems. The exact-cover engine did not solve them. There is no official grade, blind benchmark or evidence that the framework improved Olympiad performance.

**Most transferable finding.** A useful intermediate object can be specified by what it must preserve. For the geometry problem, the centre is forced before any radius is calculated. For the inequality, an exact square identity forces a narrow family of rational substitutions. In the number-theory follow-up, counting pairs that agree under several tests requires an object that accounts for *every* agreement, including repetitions at the same prime. A determinant supplies that accounting in every degree. We also found a precise limit to what a restricted search for modular certificates can prove.

[First submissions](ATTEMPTS.md) · [Full counting argument](COLLISION_ARGUMENT.md) · [Interactive lab](V63_Transfer_Lab.html) · [Reproduction guide](README.md) · [Claim ledger](CLAIM_LEDGER.tsv)

### 1 · What was fixed before seeing solutions?

We chose the whole first day of the 49th IMO, held in Madrid in 2008, outside the recent sequence of first-day reviews. We recorded the [selection](PLAN.md), retrieved the [official question paper](https://www.imo-official.org/assets/documents/problems/2008/2008_eng.pdf), wrote proofs including the limitations of the approaches, and hashed the [submissions](ATTEMPTS.sha256). Only then did we retrieve the [official shortlist with solutions](https://www.imo-official.org/assets/documents/problems/2008/IMO2008SL.pdf). Local hashes give integrity checks. They do not independently establish chronology. The geometry problem and smaller-root idea felt familiar. Public pretraining exposure is possible for all three. The mathematical follow-ups and code came after the comparison.

| Problem | Essential move in the frozen attempt | Published comparison | Assessment |
|---|---|---|---|
| 1 · Geometry | Determine the only possible centre. Compare squared radii without locating six endpoints. | Shortlist G1, pp. 29–30. The parallelogram and vector solutions obtain the same invariant. | Complete internally. Ordinary geometry already explains the move. |
| 2 · Inequality and rational equality | Turn a product into a relation among pairwise products. Draw a line from an excluded rational point. | A2, pp. 9–10. Same square identity. The published discriminant construction gives the same triples up to swapping two entries. | Both parts complete internally. Alternative derivation of a known family. |
| 3 · Prime divisor | Choose the prime first. Express the missing margin as a positive odd difference. | N6, p. 50. The official solution also restricts the prime modulo eight, raising a coefficient from one to at least five. | Complete for the stated question. The published solution is stronger. |

### 2 · Geometry: identify what the answer would force

Each pair is symmetric about a side midpoint. The perpendicular bisectors of these pairs determine the circumcentre O of the original triangle. For midpoint M of BC, and either corresponding endpoint X, the remaining obligation is that \(OX^2=OM^2+MH^2\) be independent of the side. With O as origin, the orthocentre vector is \(h=a+b+c\). Then \(2m=h-a\) and \(2(h-m)=h+a\). The parallelogram identity gives

\[
                 OX^2=\frac{OH^2+R^2}{2}.
\]

The published vector argument expands the dot products directly. Our form makes cancellation transparent. The common radius is the square root of the displayed quantity.

**A converse from the frozen work.** Move H to P in the construction. Define \(F_i(P)=|m_i|^2+|P-m_i|^2\) for the three side midpoints. The change in the difference between two squared radii is exactly

\[
 F_i(P)-F_j(P)=-2(P-H)\cdot(m_i-m_j).
\]

The midpoint triangle is nondegenerate. A vector orthogonal to two independent midpoint differences must vanish. Hence H is the unique point giving equal squared radii about O. If the three pairs are nondegenerate, their common circle already forces O. This is an instance where subtracting two quadratic obligations leaves a linear condition. It does not require searching for a polynomial degree.

**Check.** We took all acute triangles among 36 integer points on the radius-65 circle. All 1,632 passed the exact dot-product and squared-radius checks. All 4,896 prescribed nonzero perturbations broke equality. This is an arithmetic audit of the formulas, not the proof.

### 3 · Algebra: use a forbidden object, then classify the available substitutions

Write \(a=x/(x-1)\) cyclically and \(s=a+b+c\). The product constraint cancels the cubic terms and gives \(ab+bc+ca=s-1\). Thus the gap in the inequality is exactly \((s-1)^2\). Cauchy's lower bound \(s^2/3\) by itself misses the target even at equality.

The equality locus is a circle in the plane \(s=1\) on the unit sphere. The point \((1,0,0)\) is disallowed in a final answer, yet it is a convenient centre for a family of lines. The second intersection in direction \((-1,t,1-t)\) gives

\[
(x,y,z)=\left(-t(t-1),-\frac{t}{(t-1)^2},\frac{t-1}{t^2}\right),\qquad t=2,3,\ldots .
\]

The official discriminant method reaches the same family. This example is a warning against pruning every intermediate object that would be invalid as a final witness. The line construction is standard rational parametrisation. It was chosen manually.

**Post-comparison result.** Fix the desired square identity. Which nonconstant real rational functions f could possibly satisfy

\[
\sum f(x)^2-1=\left(\sum f(x)-1\right)^2,\qquad xyz=1
\]

as a rational identity, with the sums running over x, y and z? They are exactly

\[
                     f(t)=\frac{t^k}{t^k-1},\qquad k\in\mathbb Z\setminus\{0\}.
\]

If f must be defined at every nonzero real argument other than 1, k must also be odd. In the fractional linear class only \(t/(t-1)\) and \(1/(1-t)\) survive. This classifies the **specified square certificate**. It does not say that every proof of the inequality needs that identity.

**Proof.** Expanding shows that the identity is equivalent to
\(\prod f(x)=\prod(f(x)-1)\). Set \(g=f/(f-1)\), a nonconstant rational function. Then \(g(x)g(y)g(1/(xy))=1\). We may work at generic arguments, so we need not assume a value at 1. Taking the logarithmic derivative with respect to x, meaning differentiate and divide by the function, gives \(L(x)=L(1/(xy))\) for \(L(t)=tg'(t)/g(t)\). The two arguments can vary independently, so L is constant. Write \(g(t)=t^k u(t)\) where k is its integer order at zero and u is regular and nonzero there. The constant must be k by evaluating the resulting expression at zero. Then \(u'=0\), so \(g=Ct^k\). The original equation gives \(C^3=1\) and C is real. Invert the substitution and check directly. At \(t=-1\) even exponents have a pole. Odd exponents have no additional nonzero real poles. ∎

The product identity and the involution are ordinary algebra. This argument is related to the power characters of the multiplicative group, for which [algebraic group notes](https://metaphor.ethz.ch/x/2020/fs/401-3201-00L/ex/alg-gps-2020.pdf) provide background. We make no priority claim.

**Check.** Independently expanding cleared bivariate polynomials for 2,736 primitive fractional linear maps with integer coefficients of magnitude at most four left exactly those two maps. We also checked 1,000 equality triples and 4,692 admissible rational grid triples exactly, including five equality cases in the latter grid. The program was given the identity template after the official comparison.

### 4 · Number theory: a limit on what one search language can discover

For any odd prime p admitting a square root of −1, choose the smaller positive root n and let \(d=p-2n\). Then d is positive and odd and

\[
                         d^2+4=kp,\qquad k\ge1 .
\]

If \(p>13\), then \(d\ge5\) and \(d^2\ge p-4>p-d=2n\). There are infinitely many such primes by the elementary product construction in the frozen submission. Each n has finitely many prime divisors of \(n^2+1\). This completes the problem.

For \(p\equiv1\bmod8\), the official N6 argument shows \(k\equiv5\bmod8\). There is a short way to finish. Substitute \(p=2n+d\), obtaining \(d^2\ge10n+5d-4>10n\). This short deduction is post-comparison. Our first submission proved the weaker required statement for a broader set of primes.

**The supplied representation in the follow-up.** For \(n^2+c\), c a positive integer, the search receives \(d^2+4c=kp\), d odd and the option of a prime progression. It does not derive those inputs. What it constructs is a progression modulus that rules out all insufficient small k by local residue tests.

**Exact ceiling in the progression family \(p\equiv1\bmod M\).** For even M, the local implication only sees \(k\equiv d^2+4c\bmod M\). It can never force \(k>4c+1\). The residues \(d=1,\ k=4c+1\) pass for every M. Requiring d to be large does not help a fixed residue test, since an odd representative congruent to one can be arbitrarily large. This is a statement about the permitted tests. It does not assert the existence of infinitely many primes realising that k.

Conversely one can always reach \(4c+1\) in this language. It suffices to block \(d^2\equiv-u\bmod M\) for every positive odd \(u<4c\). Even k are impossible. For odd square u, use modulus four. For a nonsquare positive odd u, some prime occurs to an odd exponent e in u. Modulo that prime to power e+1, −u cannot be a square because its valuation is odd. Taking the least common multiple of these local moduli and four works. In particular M is common to every smaller c as well.

To turn this conditional obstruction into infinitely many actual examples for any fixed c, require the prime to be 1 modulo \(\operatorname{lcm}(M,8c)\). [Dirichlet's theorem](https://math.mit.edu/classes/18.785/2021fa/LectureNotes18.pdf) supplies infinitely many primes, and [quadratic reciprocity and its supplementary laws](https://math.stanford.edu/~conrad/154Page/handouts/undergraduate-number-theory.pdf) make −1 and every prime factor of c squares modulo p. Choose the smaller root as before. Then \(d^2\ge 2(4c+1)n+(4c+1)d-4c>2(4c+1)n\). This argument deliberately uses stronger background results than the initial contest submission. The smallest local M need not itself guarantee existence of the required roots.

**Restricted search results.** We searched the even M in increasing order, sharing work across c from 1 to 32. These are minimum moduli for the local test above.

| Values of c | Least M | Prime powers making up M |
|---|---:|---|
| 1 | 8 | 8 |
| 2 | 20 | 4, 5 |
| 3 | 24 | 8, 3 |
| 4–5 | 72 | 8, 9 |
| 6–11 | 168 | 8, 3, 7 |
| 12–17 | 360 | 8, 9, 5 |
| 18–27 | 840 | 8, 3, 5, 7 |
| 28–29 | 2,520 | 8, 9, 5, 7 |
| 30–32 | 3,192 | 8, 3, 7, 19 |

For c=2, for example, the odd deficits are 1,3,5,7. Modulo four rules out 1 and 5. Modulo five rules out 3 and 7. Their union proves that 20 works. The two methods below independently found the same minimum, with a separate audit of every smaller even modulus.

| Implementation | Candidate M | Square residues evaluated | Other recorded work | Local elapsed |
|---|---:|---:|---|---:|
| Direct, using symmetry and early exit | 1,596 | 41,105 | Reuses the smallest unresolved c | 9.74 ms |
| Prime-power sets plus union | 1,596 | 97,348 | 279 masks, 17,856 membership tests, 4,304 unions | 12.41 ms |

**Negative result.** The set representation gave a compact explanation but increased work. Both methods still enumerated M. The local method cached prime-power masks, and factoring time is included in its elapsed time. Timing is machine-dependent. This does not settle the speed of alternative minimum-cover algorithms.

**Change the language and the ceiling moves.** In an additional search, allow \(p\equiv a\bmod M\) with M divisible by four, a a unit and \(a\equiv1\bmod4\). Seek \(k\ge13\) when c=1. The first acceptable pair in increasing M then a was **M=52, a=49**. It took 75 pairs and 1,346 residue evaluations. Since \(k\equiv1\bmod4\), the only positive candidates below 13 are 1, 5, 9. Modulo 13 these would require d² congruent to 6, 7 or 8 respectively, all nonsquares. Hence

\[
                     p>2n+\sqrt{26n}
\]

for every such prime with the smaller root. Indeed \(d^2\ge26n+13d-4\). Dirichlet's theorem supplies the prime progression and −1 has a root since \(p\equiv1\bmod4\). The sample \(p=881,n=387\) has \(d=107,k=13\). It attains the cofactor threshold. Even for c=1 the broader literature gives much stronger asymptotic conclusions. We are comparing the available local moves.

In fact any finite target K can be forced if unrestricted coprime progressions are allowed. For each positive k below K choose a distinct prime \(q>5\) avoiding k. Choose a nonsquare b modulo q different from −4, and require \(p\equiv (b+4)/k\bmod q\). This is a unit and forbids that k. Combine these constraints with \(p\equiv1\bmod4\) by the Chinese remainder theorem and use Dirichlet. The price is a potentially very sparse progression. This post hoc construction targets a specified finite K, with no uniform density or computational efficiency claim.

### 5 · A larger step beyond the official question

The official N6 comment suggests multiplying many quadratic values. To control the contribution of small primes, we considered a different finite object: a grid of coefficient vectors. For \(t^2+1\), assign each point \((u,v)\) the answer \(u+rv\) modulo p for every root r of −1. Two matching answers force p to divide the squared distance. If two roots give a match for the same pair, the **square** of p divides that distance squared. This prevents double counting from invalidating the estimate.

In higher degree the same role is played by the determinant of multiplication by the difference polynomial, taken modulo the given irreducible polynomial. Independent evaluations force independent losses of rank. Its determinant must pay a factor of p for each loss. The [full proof](COLLISION_ARGUMENT.md) yields a lower proportion \(1-1/d\) of indices with prime factor above \(N h(N)\) for any fixed irreducible integer polynomial of degree \(d\ge2\) and \(1\le h(N)=o(\log N)\), in the lower-limit sense. It uses elementary prime counting bounds, without a prime-distribution theorem in arithmetic progressions.

[Maynard and Rudnick](https://www.math.tau.ac.il/~rudnick/papers/Riv_Parma_12-1-2021_08.pdf) already discuss the related density and large-prime conclusions. [Walsh's account of the larger sieve](https://arxiv.org/abs/1105.1551) gives the relevant counting precedent. The determinant proof is an internal derivation. Its originality and validity have not been independently adjudicated.

**Audit.** For \(t^2+1\) a 100-point grid produced 12,900 ordered agreement events across 23 prime/root combinations, including 300 ordered pairs with repeated hits at the same prime. Grouping used 2,300 evaluations versus 113,850 direct unordered pair evaluations. For \(t^4+t+1\) the corresponding figures were 13,568 versus 1,729,920. These are different operations, and the direct audit also checked determinants, so a wall-time speedup would be misleading. On the reducible control \(t^2-1\), 1,140 ordered pairs gave determinant zero. This is precisely where the finite logarithmic bound breaks.

We stripped small primes from five examples and independently factored 10,000 values. At N=2,000, 1,083 of the first 2,000 values of \(n^2+1\) had a prime factor above \(N\sqrt{\log N}\). No numerical observation is used as proof. The geometry, algebra and prime-root checks took 0.33, 0.08 and 0.12 seconds. The grid and frequency script took 1.97 seconds, and the independent audit took 16.64 seconds. All times are from one CPython run. Manual work and literature review are outside these measurements.

### 6 · Where this leaves the project

What transferred was a way to specify a missing object. The geometry needed a common centre, the algebra needed a transformation preserving a product identity, and the prime argument needed a nonzero integer recording several constraints at once. A repeated operation, such as grouping, can help greatly in one problem and lose to direct enumeration in another. A useful next test must charge for discovering the encoding itself.

V62's trained scheduler still tied its fixed training winner and missed eight held cases. V61's primary comparison lost and matched confirmation tied. V60's full-table and proof-cost limits stand, as do the earlier negatives in the handover. We ran no Qwen trial, token-level intervention, human experiment or matched Olympiad comparison.

**V64 proposal.** Return to the executable engine. Use a short failed search as evidence for whether to continue, derive an additive obstruction or condition on a choice and try a stronger proof. Hold out new families including signed-consistent impossibilities. Compare with ordinary minimum-column search, the frozen 64-state delay, immediate algebra, and conventional presolve. Require a verified proof, charge failed attempts and bound coefficient growth. Do not supply the method that wins on each instance. The next manual mixed transfer is due approximately at V66–68.
