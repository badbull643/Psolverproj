# IMO 2014 Day 1 internal first pass
Official statements https://www.imo-official.org/assets/documents/problems/2014/2014_eng.pdf . Manual, possible prior exposure. No external grading. No official solutions consulted before this freeze.

## P1
Write D(n) for the sum through n minus n times a(n). The goal is precisely D(n)>0 and D(n+1)≤0. D(1)=a(0)>0 and D(n+1)−D(n)=−n(a(n+1)−a(n))≤−n. There is exactly one crossing. A single residual handles both inequalities.

## P2
The largest guaranteed k is floor(sqrt(n−1)). Put k equal to that value. If every k by k square is occupied, choose any k consecutive rows. In their first k² columns partition into k disjoint blocks of k columns. Those blocks consume all k rooks. Thus the last column can never have a rook because every row is in some such window. Contradiction.

For m=k+1, number rows and columns from zero. On m² rows map jm+i to im+j, with 0≤i,j<m. Any m consecutive rows give one column in each block i. Their offsets are either constant or j+1 for smaller i and j for larger i, so consecutive sorted columns differ by at most m. Both exterior gaps have length <m. Hence every m-square is occupied. Keep just the first n rows and compress the columns by deleting those whose rooks were removed. Consecutive row windows remain original windows and gaps cannot increase. This proves sharpness. Disjoint demands saturate a budget, and the transpose construction keeps local gaps bounded.

## P3
Use complex coordinates H=0, A=i, B=−b, D=d for positive b,d. By the right angles, intersecting BC and DC gives C=d−b−ibd. Write S=−bu+i(1−u), T=dv+i(1−v). Both parameters lie strictly between 0 and 1 by the angle conditions and interior hypothesis (the endpoints B,D would make angles undefined, and if S=A or T=A the triangle's other two rays must straddle the vertical in a way requiring care, addressed below).

The directed rotation HC to HS is clockwise by the interior condition and the order S,C,T around the triangle. SC to SB is clockwise by convexity. Thus the real part of S(C−S) times the conjugate of C(−b−i) vanishes. This condition also holds at u=0 if S=A, and its expansion excludes that endpoint. Reflection gives the analogous condition for T. Symbolic expansion gives
    d²(1−u)=b²u(d²+1−u)
and its mate with b,d and u,v interchanged. Indeed S,C,T are counterclockwise in the complex plane because A,B,C,D occur counterclockwise, and S,T are before and after C, so HC to HS has the asserted orientation. The same argument holds if one is A.

Set v' = b²u/d² = (1−u)/(d²+1−u). Then b²(1−v')=d²v'(b²+1−v') by substitution. The equation for v has just one solution in (0,1), since b²(1−v)/(b²+1−v) decreases strictly and d²v increases. Hence v=v'. Now |S|²/(1−u) = 1−u + b²u²/(1−u)=1−uv. By reflection |T|²/(1−v)=1−vu. Thus H,S,T lie on the circle |z|²=(1−uv)Im z tangent at H to the real axis. The real-part expansion was obtained with SymPy. This is conventional coordinate elimination.
