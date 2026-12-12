# IMO 2013 Day 1 manual first pass
Official statements at https://www.imo-official.org/assets/documents/problems/2013/2013_eng.pdf . Possible prior exposure. No solutions used before recording these attempts.

## P1
The required product factors 1+(2^k−1)/n. For k=1 use n. For even n split off (n+2^k−1)/(n+2^k−2). The remaining factor is 1+(2^(k−1)−1)/(n/2). For odd n split off (n+1)/n instead. The remaining factor is 1+(2^(k−1)−1)/((n+1)/2). Each step leaves the same obligation with a positive integral denominator and exponent reduced by one. This is also a constructive algorithm.

## P2
Claim 2013. Around a circle alternate red and blue except for one pair of adjacent blues. Each of 4026 bichromatic polygon edges needs a separating crossing. A line misses vertices and can cross at most two such edges, giving 2013.

Prove the upper bound for any colouring of 2m+1 points by induction from one point. Remove the two endpoints of any hull edge and separate the remaining points using at most m−1 lines. Perturb lines slightly preserving their signs on the remaining finite set so they avoid both removed points. If the removed points already lie in distinct regions, a single parallel displacement of their supporting line isolates both on one side, away from all old points, and they stay separated. This same cut works for two of the same colour. If opposite in the same region, it contains at most one colour of old points. Isolate just the point of the other colour by a line cutting off this extreme vertex. With an empty region either will do. Adding lines never merges regions. Add arbitrary harmless lines if exact count required. The continuation determined which of two isolations was needed.

## P3
Use side lengths a=y+z, b=x+z, c=x+y opposite A,B,C, with x,y,z positive by triangle inequalities. Since the two tangents from each vertex to an excircle have equal lengths, BA1=z and CA1=y, and cyclically. For example, writing BA1=t gives c+t=b+(a−t) so t=(a+b−c)/2=z. Thus A1=(yB+zC)/(y+z).

Write P for the circumcentre of the three contact points, r for their common distance and A',B',C' for PA²−r², PB²−r², PC²−r². Squared distance to a weighted average gives yB'+zC'=yz(y+z) and its cyclic mates. Solving, A'=[xy(x+y)+xz(x+z)−yz(y+z)]/(2x), and cyclically. Set L=(A'−B',A'−C'), D=(c²,b²) as columns. Let G be the Gram matrix of B−A,C−A, with diagonal D and cross term (b²+c²−a²)/2. If O is the circumcentre of ABC, twice the projections (inner products with these basis vectors) of P−O form L. Twice those of O−A form D. The hypothesis is therefore
    Lᵀ adj(G) L − Dᵀ adj(G) D = 0.
The exact factorisation computed in geometry.py is
    −abc (b²+c²−a²)(a²+c²−b²)(a²+b²−c²) [Σ_sym x²y − 2xyz] / (32 x²y²z²).
Here the sum runs over all six ordered pairs of different variables. AM-GM gives Σ_sym x²y ≥6xyz. Hence one Pythagorean factor vanishes. The Gram determinant is positive by noncollinearity. This was a conventional symbolic proof. The subtraction eliminated the unknown common radius and linearised the centre condition.
