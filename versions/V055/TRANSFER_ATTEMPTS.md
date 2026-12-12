# V55 frozen manual proof attempts · IMO 2009 Day 1

Read the [official English paper](https://www.imo-official.org/assets/documents/problems/2009/2009_eng.pdf). No solution source was opened before this record. These public problems and methods could have occurred in pretraining. I recognise these as standard olympiad themes and cannot separate recall from construction. These proofs are written by the assistant, outside the executable study. No timed sitting, external grading or comparative inference.

## P1 · Number theory

Assume the last divisibility holds too. Then every cyclic pair satisfies aᵢ aᵢ₊₁ ≡ aᵢ modulo n. In the product of all k entries starting at aᵢ in cyclic order, contract the last pair to its first member. Repeat from the right until only aᵢ remains. This works from every starting point. By commutativity the full product is one common residue for all entries. Integers 1 through n give distinct representatives modulo n, contradicting distinctness. For n = 1 there are no such distinct entries.

The useful object here is a common expression whose value is forced independently in several ways. A straightforward repeated substitution proof suffices. No cancellation of a possibly nonunit was used.

## P2 · Geometry

Apply a similarity placing the midpoint M at the origin with P = (−1,0) and Q = (1,0). Let A = (u,v), where v ≠ 0. Interior division on the two sidelines gives B = Q + t(Q − A) and C = P + s(P − A) for positive s,t. Thus 2K = t(Q − A) and 2L = s(P − A).

Tangency at M to the horizontal line makes the centre of Γ equal to (0,c). Its equation is |Z|² = 2c Zᵧ. Substituting K and L and dividing by the respective positive parameters gives
\[
t |Q-A|^2=-4cv=s |P-A|^2 .
\]
With respect to the circumcircle of ABC the powers at Q and P are respectively −t|Q−A|² and −s|P−A|² by the intersecting chords theorem. Since power at X is OX² minus the common squared radius, equal powers prove OP = OQ.

The shared parameter c is forced by a common tangent circle. Midpoint coordinates eliminate it. This is a standard coordinate and power argument. Geometry made choosing the coordinate origin useful.

## P3 · Sequences

Write f(n) = sₙ. Let f(f(n)) = an+b with a a positive integer and b integral. Since f is strictly increasing with integer values,
\[
1\le f(f(n)+1)-f(f(n))\le f(f(n+1))-f(f(n))=a.
\]
The middle difference is affine in n by the two hypotheses, hence constant h. Write dᵢ = f(i+1)−f(i). Then 1 ≤ dᵢ ≤ a since the increase of f between f(i) and f(i+1) is a and is at least dᵢ. Let m and M be the attained minimum and maximum of these finitely many possible gap values.

Now f(an+b) = a f(n)+b by associating the triple composition in two ways. Also
\[
f(an+b+h)=f(f(f(n)+1))=a(f(n)+1)+b.
\]
Consequently in the block of a consecutive gaps starting at index an+b, the first h gaps sum to a, and all a gaps sum to a dₙ. The remaining a−h gaps therefore sum to a(dₙ−1). Choose n attaining m and then n attaining M. This yields
\[
am\ge a+(a-h)m,\qquad aM\le a+(a-h)M.
\]
Thus hm ≥ a ≥ hM, so m = M. All gaps are equal. This includes h = a and never divides by a−h.

The useful extra object is the same block of gaps evaluated using two nested substitutions. Its initial contribution is independent of n, so extremal bounds on the residue close the proof. The key step is index alignment, which the finite grammar does not construct on its own.
