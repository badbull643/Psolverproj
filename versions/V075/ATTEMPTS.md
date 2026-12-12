# V75 · First written solutions before consulting published solutions

IMO 2020 Day 1 · [Official statements](https://www.imo-official.org/problems/2020/eng.pdf) · 12 December 2026. Statements were retrieved from the official paper. The search results also identified the shortlist title. No solution text was consulted for these attempts. Prior exposure or recall is possible. The following are proof candidates, with no assigned score.

## 1 · Geometry

Let α=∠PAD and β=∠CBP. Then ∠PBA=2α, ∠DPA=3α, ∠BAP=2β and ∠BPC=3β. The requested point is the circumcentre O of APB.

Indeed 4α and 4β are strictly less than 180° from triangles APD and BPC. The side AP subtends the acute angle 2α at B, so O is on B's side of AP and ∠AOP=4α. Since P lies inside the convex quadrilateral, rays AB and AD lie on opposite sides of AP. Thus D and O are opposite across AP. Since ∠ADP=180°−4α, O lies on the circle ADP on the arc AP missing D. OA=OP, so O is the midpoint of that arc and DO is the internal angle bisector. The argument for BP uses ∠BAP=2β and ∠BCP=180°−4β. Thus CO bisects the required angle too. Finally OA=OB.

How the point arose in this attempt. Put A=(0,0), B=(1,0) and P above the axis. A provisional calculation of the intersection height gave −cot(2α+2β)/2 when the denominator in the line intersection was nonzero. This suggested the circumcentre. The arc proof above works even in the parallel-direction degeneracy. The equidistance obligation was a useful clue. No frequency argument was involved.

## 2 · Inequality

For the ordered positive a,b,c,d summing to one, put t=1−a and M=a+2b+3c+4d. Then M=1+2t+d−b≤1+2t. Weighted AM–GM gives
$$ a^a b^b c^c d^d \le a^2+b^2+c^2+d^2. $$
If a<1/2 the sum of squares is at most a, and a(3−2a)<1. If a≥1/2 the sum is strictly below a²+t² because the smaller entries are positive. Multiplication by 1+2t gives the upper bound
$$ (1+2t)((1-t)^2+t^2)=1-2t^2(1-2t)\le1. $$
Strictness follows in both cases. I considered entropy and a mixture of uniform prefixes first, then found the two elementary upper bounds. The useful move was to preserve only the largest entry and remaining mass. No special role for the V74 mechanism.

## 3 · Coloured weights

Pair i with 4n+1−i for i from 1 to 2n. Use colours as vertices, and draw an edge between the two colours in each pair, including loops. Every vertex has degree four counting loops twice. Every connected component has twice as many edges as vertices, hence an even number. Take an Euler circuit in each component and assign successive edges alternately to two piles, keeping both stones of a pair together. Every arrival and following departure have opposite pile labels, including the wraparound. Thus each colour has two incidences in each pile. This counts ends of loops correctly. Each pile has 2n stones, hence n pairs of the same weight 4n+1, giving equal totals.

I initially considered consecutive pairs and balancing the signs of their unit differences. Complementary pairs make equal weight automatic once the local colour obligations are satisfied. This is the closest example of changing the representation to preserve exactly the needed information. Pairing complements is a sufficient construction. The original conditions do not force that pairing.
