import json, time, statistics, itertools
from collections import Counter
from sympy import Matrix, Rational, diag, eye, zeros

def variations(coeff):
    s=[c>0 for c in coeff if c]
    return sum(i!=j for i,j in zip(s,s[1:]))

def inertia(H):
    # All roots real. Descartes sign changes count positive and negative roots exactly.
    c=H.charpoly().all_coeffs()
    return variations(c),variations([(-1)**j*x for j,x in enumerate(c)])

def check_coordinate(A,B,J):
    n=A.rows
    E=eye(n)
    U=E[:,[i for i in range(n) if i not in J]]
    common=E[:,list(J)]
    O=zeros(n,U.cols)
    T=Matrix.vstack(Matrix.hstack(common,U,O),Matrix.hstack(common,O,U))
    return inertia(T.T*diag(-A,B)*T)[1]==0

import resource
t=time.perf_counter()
rows=json.load(open('real.json'));gen=json.load(open('directions.json'))
extra=0
for s,a,b in json.load(open('bounds.json')):
    A,B=Matrix(a),Matrix(b);n=A.rows;r=rows[s];k=r['rank']
    if inertia(B-A)[1]:
        assert k==-1 and gen[s][0] is None
        continue
    assert k==inertia(A)[0]+inertia(B)[1]
    H=Matrix(gen[s][0]).applyfunc(Rational) if k<n else zeros(n,0)
    M=Matrix(r['M']).applyfunc(Rational) if k else zeros(0,n)
    W=Matrix(r['W']).applyfunc(Rational) if k else zeros(0,0)
    assert H.rank()==n-k and M.rank()==k and M*H==zeros(k,n-k)
    P=eye(n).row_join(zeros(n,n-k));Q=eye(n).row_join(H)
    assert not inertia(Q.T*B*Q-P.T*A*P)[1]
    C=M.T*W*M
    assert W==W.T and not inertia(B-C)[1] and not inertia(C-A)[1]
    assert (C-A).rank()==(H.T*A*H).rank()
    extra+=int(r['endpoint']==n and k<n)
print('checked',len(rows),'strict from full',extra,'time',time.perf_counter()-t)
# Independently enumerate observation matrices by pivot combinations and free entries.
def direct(a):
    n=len(a).bit_length()-1;tries=0
    for k in range(n+1):
        for piv in itertools.combinations(range(n),k):
            opts=[[1<<i] for i in piv]
            for j in range(n):
                if j in piv:continue
                for i,p in enumerate(piv):
                    if j>p:opts[i]+=[v|(1<<j) for v in opts[i]]
            for basis in itertools.product(*opts):
                tries+=1
                dec=[-1]*(1<<k)
                for x,m in enumerate(a):
                    z=0
                    for v in basis:z=z*2+((v&x).bit_count()&1)
                    dec[z]&=m
                    if not dec[z]:break
                else:return k,basis,tries
tables=json.load(open('tables.json'));results=json.load(open('finite.json'));logs={}
for s,a in tables.items():
    r=results[s];st=time.perf_counter();k,b,tries=direct(a);dt=time.perf_counter()-st
    assert k==r['rank']
    for x,m in enumerate(a):
        z=sum(1<<i for i,v in enumerate(r['rows']) if (v&x).bit_count()%2)
        assert m&r['decoder'][z]
    if s.startswith('vote'):
        c=[v for v in range(len(a)) if all(a[x]==a[x^v] for x in range(len(a)))]
        assert c==json.load(open('challenge.json'))[s]['shared']
    logs[s]=[k,b,tries,dt]
print('fixed',len(logs),sum(r[2] for r in logs.values()),sum(r[3] for r in logs.values()))
json.dump(logs,open('direct.json','w'))
d=json.load(open('challenge.json'))['random']
for r in d:assert direct(r['a'])[0]==r['rank']
print('stress',len(d),'wall',time.perf_counter()-t,'RSS',resource.getrusage(0).ru_maxrss)
