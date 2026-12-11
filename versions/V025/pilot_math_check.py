import sympy as s, itertools as it
from pathlib import Path
x,y,z=s.symbols('x y z', positive=True)
assert s.cancel(1/(1+x+x*y)+1/(1+y+y/(x*y))+1/(1+1/(x*y)+1/y)-1)==0
# Cauchy denominator sum and equality conditions
assert s.expand(x*(x+2*y)+y*(y+2*z)+z*(z+2*x)-(x+y+z)**2)==0
assert s.linsolve([x+y-2*z,y+z-2*x],[x,y,z])==s.FiniteSet((z,z,z))
a,b,c,d=[s.Matrix(s.symbols(f'{k}0:2')) for k in 'abcd']
def norm(u):return u.dot(u)
assert s.expand(norm(a-b)+norm(c-d)-norm(b-c)-norm(d-a)-2*(c-a).dot(b-d))==0
assert {(i*i)%3 for i in range(3)}=={0,1}
assert [(i,j) for i,j in it.product(range(3),repeat=2) if (i*i+j*j)%3==0]==[(0,0)]
assert all((i-j)**2%4 != (2*(i+j)+1)%4 for i,j in it.product(range(4),repeat=2))
color=lambda i,j:(-1)**(i+j)
assert color(0,0)+color(3,3)==2
assert all(color(i,j)+color(k,l)==0 for i,j,k,l in it.product(range(4),repeat=4) if abs(i-k)+abs(j-l)==1)
print('Six pilot solution identities / local proof checks passed. Analytic proofs in facilitator file; no participant results.')
