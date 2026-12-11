import time,json
from sympy import Matrix,symbols,expand,diff
from run import reduce_system,search,extract,decode
x,y,z=symbols('x y z')
A=Matrix([[x,y],[z,-x]])
C=Matrix([[0,-z,y],[z,0,-x],[-y,x,0]])
T=Matrix([[x,-1],[1,0]])
H=Matrix([[x,y],[y,z]])
rho=x*x+y*y+z*z
def lap(f):
    return sum(diff(f,v,2) for v in [x,y,z])
def chain(k):
    return (x+y)**k+(y+z)**k+(z+x)**k
cases=[
    ('traceless', (A**4).trace(), (A**6).trace()),
    ('skew', (C**4).trace(), (C**6).trace()),
    ('transfer', (T**4).trace(), (T**6).trace()),
    ('symmetric_matrix', (H**2).trace(), H.det()),
    ('radial_laplacian',lap(rho**3),lap(rho**4)),
    ('pair_sums',chain(2),chain(3)),
    ('triangle',(x-y)**2+(y-z)**2+(z-x)**2,(x-y)*(y-z)*(z-x)),
    ('complex_power',x**2-y**2,2*x*y)]
out={}
B=[[1,1],[1,-2],[-2,1]]
for name,u,v in cases:
    f=list(Matrix(B)*Matrix([u,v]))
    f[-1]-=3
    expr=[str(expand(p)) for p in f]
    start=time.perf_counter()
    _,W=reduce_system(B,expr)
    answers=[search(W,mode) for mode in ['root','jacobian']]
    out[name]=[B,expr,answers,time.perf_counter()-start]
    print(name,[(a['status'],a.get('h')) for a in answers])
for name,B,F in json.load(open('inputs.json')):
    if name in ['A9','B9']:
        start=time.perf_counter()
        _,W=reduce_system(B,F)
        h=extract(W[0],5)
        dec=[decode(w,h) for w in W]
        assert all(dec)
        out[name]=[B,F,[dict(h=str(h.as_expr()),decoder=dec)],time.perf_counter()-start]
        print(name,h.as_expr())
json.dump(out,open('follow.json','w'))
print(sum(r[-1] for r in out.values()))
