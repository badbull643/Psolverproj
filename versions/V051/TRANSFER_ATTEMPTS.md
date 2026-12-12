# Transfer · IMO 2010 Day 1

[Official statements](https://www.imo-official.org/problems/2010/eng.pdf). These public problems may have appeared in training. No grading claim. All three are unsupported by the executable V51 language. These are manual mathematical attempts before opening the official solution collection. Variable names follow the official statements.

## 1 · Floor identity

Zero works. If f is not identically zero, setting x=1 forces c=f(1) nonzero and f(y)=c floor(f(y)). Setting y=1 then gives floor(c)=1 and f(floor(x))=f(x). If f(0) is nonzero, x=0 forces every floor(f(y))=1, hence f is constant c. Otherwise f(1/2)=0. Taking x=-1 and y=1/2 gives f(-1/2)=0, hence f(-1)=0. Now x=y=-1 gives f(1)=0, impossible. The constant solutions are zero and all c in [1,2). Here substitution alone suffices. No benefit from the draft controller.

## 2 · Incentre and midpoint

Put D at the origin with AD the y-axis, A=(0,v), I=(0,i), 0<i<v. The circumcircle has equation x²+y²=ux+vy. The standard arc midpoint lemma gives DB=DC=DI. Indeed angle DBI equals A/2+B/2 from the arc and angle bisector, as does DIB by the exterior angle at I. Thus BC is ux+vy=i². Write F=(f,h), f nonzero by the strict angle condition. Reflecting AF about AD gives E=A+t(-f,h-v). The second circle intersection yields t=(v²-i²)/(f²+(h-v)²) on using uf+vh=i².

The second intersection of DG with the circle is X=z(f,h+i), z=i(i+v)/(f²+(h+i)²). The condition X on EI is z(2h+i-v+(v-i)/t)=i. It follows directly from (v+i)(2h+i-v)+f²+(h-v)²=f²+(h+i)². The key was selecting coordinates that made the final collinearity check linear in the intersection parameter. The V51 tool did not choose those coordinates.

## 3 · Positive integer function

The candidate g(m)=m+c works for integer c≥0. Aim to force consecutive differences of absolute value one. For every prime p, suppose g(a) and g(b) coincide modulo p. Pick a positive n making the p-adic valuations of g(a)+n and g(b)+n both odd. If their difference is divisible by p², choose g(a)+n congruent to p modulo p². Otherwise choose g(a)+n congruent to p³ modulo p⁴, giving valuations three and one. This second choice repairs the failure of the naive simultaneous valuation-one idea at p=2. Both square conditions now force p to divide a+g(n) and b+g(n), hence a=b modulo p. Thus no prime divides any difference of successive values. Each step is +1 or -1. Equality of any two outputs would force their indices to agree modulo every prime, hence they are equal. A direction change would revisit a value and perpetual descent is impossible in the positive integers. Therefore all steps are +1.

This example does have a conditional repair pattern. The equal-residue condition creates a smaller obligation of arranging two odd valuations. The usable distinction is divisibility by the square of the prime. This is ordinary number-theoretic reasoning, without evidence of a comparative performance gain.
