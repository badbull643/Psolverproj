import json,itertools,time
from sympy import Matrix, symbols, solve, sympify, expand
from functools import lru_cache
s=time.perf_counter()
t=symbols('t',real=True)
data=json.load(open('inputs.json'))
raw=json.load(open('raw.json'))
V,P=json.load(open('joint.json'))
V=[Matrix([sympify(x) for x in v]) for v in V]
grid=[Matrix(x) for x in [(1,0),(0,1),(1,1),(1,-1)]]
T=Matrix([[2,3],[3,5]])
keys={x for row in P for x in row[:2]}
assert len(P)==len(set(tuple(row[:2]) for row in P))==len(keys)*(len(keys)-1)//2
directions={k:Matrix(raw[k]['eliminate'][0]['M']).nullspace()[0] for k in keys}
def minors(A,B):
    v=Matrix([1,t])
    K=(B-A).row_join(B*v).col_join((v.T*B).row_join(v.T*B*v))
    return [expand(K.extract(J,J).det()) for J in [(2,),(0,2),(1,2),(0,1,2)]]
F={k:minors(Matrix(a),Matrix(b)) for k,a,b in data if k in keys}
roots=sorted({r for p in set(itertools.chain(*F.values())) if p!=0 for r in solve(p,t) if r.is_real})
slopes=roots+[roots[0]-1,roots[-1]+1]+[(a+b)/2 for a,b in zip(roots,roots[1:])]
@lru_cache(None)
def sign(p,z):
    return bool((p.coeff(t,2) if z is None else expand(p.subs(t,z)))>=0)
def valid(k,v):
    z=v[1]/v[0] if v[0] else None
    return all(sign(p,z) for p in F[k])
def profile(vectors):
    return {k:{i for i,v in enumerate(vectors) if valid(k,v)} for k in keys}
alternative=profile([Matrix([1,a]) for a in slopes]+[Matrix([0,1])])
orig=profile(V)
base=profile(grid)
changed=profile([T*v for v in grid])
hits=0
for k,j,allowed,a,b,small in P:
    assert set(allowed)==orig[k]&orig[j]
    assert bool(allowed)==bool(alternative[k]&alternative[j])
    assert set(small)==base[k]&base[j]
    assert a==valid(j,directions[k]) and b==valid(k,directions[j])
    hits+=bool(changed[k]&changed[j])
print('cells',len(slopes)+1,'pairs',len(P),'recoded grid hits',hits,'seconds',time.perf_counter()-s)
