import sympy as q
from math import isqrt
b,d,u=q.symbols('b d u',positive=True)
i=q.I;C=d-b-i*b*d;S=-b*u+i*(1-u)
F=d*d*(1-u)-b*b*u*(d*d+1-u)
assert q.expand(q.re(q.expand(S*(C-S)*q.conjugate(C*(-b-i))))+(b*b+1)*F)==0
v=(1-u)/(d*d+1-u)
for g in (b*b*(1-v)-d*d*v*(b*b+1-v),b*b*u*u+(1-u)**2-(1-u)*(1-u*v),d*d*v*v+(1-v)**2-(1-v)*(1-u*v)):
    assert q.factor(g.subs(b,q.sqrt(d*d*v/u)))==0
print('P3 identities passed')
for n in range(2,501):
    m=isqrt(n-1)+1
    a=[j%m*m+j//m for j in range(n)]
    ranks={v:i for i,v in enumerate(sorted(a))};p=[ranks[v] for v in a]
    assert len(set(p))==n
    for j in range(n-m+1):
        L=[-1]+sorted(p[j:j+m])+[n]
        assert max(y-x for x,y in zip(L,L[1:]))<=m
print('P2 constructions through 500 passed')
