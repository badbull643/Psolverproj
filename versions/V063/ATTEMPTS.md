# V63 · First mathematical submissions

These are the pre-comparison arguments for all three problems of [IMO 2008, Day 1](https://www.imo-official.org/assets/documents/problems/2008/2008_eng.pdf), 16 July. We used the question paper only. Problems are restated in compressed notation. All three look familiar as public Olympiad material, especially the geometric configuration and the standard smaller-root trick. There is no reliable way to exclude prior exposure. These are manual model-written proofs rather than runs of a solver. No marks are claimed.

## 1 · Common circle

In acute ABC with orthocentre H, take the two points of each sideline at distance MH from its midpoint M. Show that all six points are concyclic.

**Argument.** For a single pair on BC the perpendicular bisector is the perpendicular bisector of BC. Thus any common centre is forced to be the circumcentre O. This converts a construction into a single remaining obligation, that the three squared radii agree.

Use O as vector origin, write a,b,c for the vertices, all of length R, and put \(h=a+b+c\). This is the orthocentre since \((h-a)\cdot(b-c)=|b|^2-|c|^2=0\) and the same holds cyclically. For \(m=(b+c)/2=(h-a)/2\), either constructed point X on BC has \(MX=MH\) and \(OM\perp BC\). Consequently

\[
OX^2=|m|^2+|h-m|^2
=\tfrac14\big(|h-a|^2+|h+a|^2\big)
=\tfrac12\big(|h|^2+R^2\big).
\]

The expression is independent of the side and of the choice of endpoint. The acuteness hypothesis puts H inside the triangle, so each side gives a nonzero chord. The expression is positive. This proves the claim.

**Extra test.** Replace H in the radii by any point P. With O still the origin let \(F_i(P)=|m_i|^2+|P-m_i|^2\). Then
\[
F_i(P)-F_j(P)=-2(P-H)\cdot(m_i-m_j)
\]
by subtracting the equality at H. The midpoints are noncollinear, so equal squared distances to O force \(P=H\). If all constructed pairs are nondegenerate, the common-centre observation gives the converse characterisation by concyclicity. Collapsed pairs require care and are excluded from this converse.

**Transfer note.** The use of the perpendicular bisectors is ordinary geometry. The two-point symmetry removes a choice. Directly tracking all six endpoint coordinates would introduce square roots the target never needs. The squared-radius discrepancy cancels to a linear form, reminiscent of V62's translated differences. No exact-cover computation occurred.

## 2 · Inequality and infinitely many rational equality cases

Take real \(x,y,z\ne1\) with \(xyz=1\). Prove \(\sum_{\rm cyc}(x/(x-1))^2\ge1\) and produce infinitely many rational triples attaining equality.

**Argument.** Put \(a=x/(x-1)\) with b and c defined analogously. The substitution is its own inverse and each new variable avoids both 0 and 1. The product condition becomes \(abc=(a-1)(b-1)(c-1)\). The cubic terms cancel. For \(s=a+b+c\) we obtain \(ab+bc+ca=s-1\). Hence
\[
 a^2+b^2+c^2-1=s^2-2(s-1)-1=(s-1)^2 .
\]
There is no positivity assumption. Equality requires and suffices that \(s=1\).

In the plane \(s=1\) use the unit sphere through the forbidden point \((1,0,0)\). Take the line in the direction \((-1,t,1-t)\) through this point. Its other intersection is
\[
 (a,b,c)=\left(1-\frac1D,\frac tD,\frac{1-t}D\right),\qquad D=t^2-t+1.
\]
Indeed these sum to one and have sum of squares one since \(1+t^2+(1-t)^2=2D\). Thus the pair sum is zero and the product condition follows in reverse. For integer \(t\ge2\), D exceeds both one and t, and \(c<0\), so all three coordinates avoid 0 and 1. Inverting gives
\[
 (x,y,z)=\left(-t(t-1),-\frac{t}{(t-1)^2},\frac{t-1}{t^2}\right).
\]
The first coordinate is strictly decreasing on these integers. This proves infinitude.

**Transfer note.** Cauchy's lower bound \(s^2/3\) alone does not reach one even at the equality locus. The reciprocal substitution comes straight from the summands. The more interesting move is to keep the forbidden point as an auxiliary object while excluding it from the final witness. Standard rational parametrisation does the rest.

## 3 · A prime beyond a moving threshold

Produce infinitely many positive integers n admitting a prime \(p\mid n^2+1\) with \(p>2n+\sqrt{2n}\).

**Argument.** First, there are infinitely many odd primes at which −1 has a square root. If there were only finitely many, let M be twice their product, with empty product one. Every prime divisor of \(M^2+1\) would be odd, would have this property and could not divide M, a contradiction.

Take any such prime \(p>13\). Given a root, choose the smaller of the two positive representatives \(r,p-r\), calling it n. Thus \(0<2n<p\). Put \(d=p-2n\). This is positive and odd. Since \(d\equiv-2n\pmod p\), the integer \(d^2+4\) is a positive multiple of p. Consequently \(d^2\ge p-4>9\), and oddness gives \(d\ge5\). It follows that
\[
 d^2\ \ge\ p-4\ >\ p-d=2n .
\]
This is precisely the desired strict inequality. A fixed n can supply only finitely many prime divisors of \(n^2+1\), so infinitely many distinct n result.

**Extra test.** For a fixed positive integer c the same construction works for \(n^2+c\). To avoid primes dividing c, choose M twice a multiple of c and of all previously listed primes. The number \(M^2/c+1\) is an integer greater than one, coprime to c and to the listed primes because \(M^2/c\) is divisible by all of them. For every sufficiently large prime produced, \(p\mid d^2+4c\). If \(p>16c^2+4c\), then \(d>4c\), hence \(d^2>p-d\). This threshold is sufficient, with no optimality claim.

**Transfer note.** Choosing n first and invoking existence of a prime divisor gives no size guarantee. Starting from the prime removes that obstruction. Choosing the smaller root only gives \(p>2n\). The leftover obligation is a quantitative gap. Expressing the whole congruence in that gap produces the square lower bound. These are conventional number-theory moves. No modular weights were computed.

## Pre-comparison status

All three submissions appear complete by internal inspection. The nondegenerate-pair caveat in the geometry converse is material. The number-theoretic extension uses positive c, which prevents a vanishing integer in the divisibility step. The route comparisons are mathematical diagnoses of limitations, not a measured record of time spent on failed attempts. No external solution was consulted before this file was prepared. Preserve the file unchanged and record any later corrections separately.
