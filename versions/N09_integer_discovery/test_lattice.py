from lattice import *
from random import Random
from itertools import product
from collections import deque,Counter
from time import perf_counter
from sympy.matrices.normalforms import hermite_normal_form
import json
R=Random(20261211)

def mod_reachable(A,b,q):
    n,m=A.shape; vs=[ints(A[:,i]) for i in range(m)]; target=tuple(int(x)%q for x in b)
    zero=(0,)*n; seen={zero}; todo=deque([zero])
    while todo:
        u=todo.popleft()
        if u==target:return True
        for v in vs:
            w=tuple((a+c)%q for a,c in zip(u,v))
            if w not in seen: seen.add(w);todo.append(w)
    return False

def ref_member(A,b):
    H=hermite_normal_form(A)
    if H.cols==0:return all(x==0 for x in b)
    try: z,params=H.gauss_jordan_solve(Matrix(b))
    except ValueError:return False
    assert not params.rows
    return all(x.q==1 for x in z)

def run():
    stats=Counter(); examples=[]; start=perf_counter()
    for _ in range(250):
        n=R.randint(1,5); m=R.randint(1,6); A=Matrix(n,m,[R.randint(-5,5) for _ in range(n*m)]); L=Lattice(A); stats['matrices']+=1
        for j in range(6):
            s=[R.randint(-8,8) for _ in range(n)]
            b=A*Matrix([R.randint(-8,8) for _ in range(m)]) if j%2==0 else Matrix([R.randint(-20,20) for _ in range(n)])
            t=ints(Matrix(s)+b); cert=L.query(s,t)
            assert verify(A,s,t,cert); assert (cert['kind']=='path')==ref_member(A,b)
            stats['random_queries']+=1;stats[cert['kind']]+=1
    for _ in range(100):
        A=Matrix(2,2,[R.randint(-4,4) for _ in range(4)])
        if not A.det():continue
        L=Lattice(A)
        for j in range(6):
            b=[R.randint(-8,8) for _ in range(2)]; c=L.query([0,0],b)
            if c['kind']!='modular':continue
            q=c['modulus']; assert not mod_reachable(A,b,q)
            for k in range(2,q): assert mod_reachable(A,b,k)
            stats['minimum_modulus_cases']+=1;stats['smaller_moduli_checked']+=q-2
    for _ in range(400):
        n=R.randint(1,5); m=R.randint(1,8); A=Matrix(n,m,[R.randint(-5,5) for _ in range(n*m)]); c=[R.randint(-20,20) for _ in range(m)]
        delta=ints(A*Matrix(c)); B=buffer(A,c); s=[b+max(0,-d) for b,d in zip(B,delta)];t=[x+d for x,d in zip(s,delta)]
        assert buffered_certificate(A,s,t,c); x=s[:]; seen=[0]*m
        for i,sign,v,tau in schedule(A,c):
            seen[i]+=sign; x=[a+b for a,b in zip(x,v)]
            assert min(x)>=0
            for j in range(n): assert abs(x[j]-((1-tau)*s[j]+tau*t[j]))<=Fraction(sum(abs(vv[j]) for _,_,_,vv in oriented(A,c)),2)
            stats['scheduled_moves']+=1
        assert x==t and seen==c; stats['buffered_paths']+=1
    for A,s,t,name in [(Matrix([[4]]),[0],[2],'parity blind'),(Matrix([[12]]),[0],[6],'prime-power required'),(Matrix([[2,1],[0,3]]),[0,0],[1,0],'mixed coordinates'),(Matrix([[2],[-2]]),[0,0],[1,2],'integer conservation'),(Matrix([[6,10]]),[0],[2],'Bezout construction'),(Matrix([[2,-1],[-1,2]]),[0,0],[1,1],'guard deadlock')]:
        c=Lattice(A).query(s,t); assert verify(A,s,t,c); examples.append(dict(name=name,A=A.tolist(),s=s,t=t,certificate=c,buffer=(buffer(A,c['counts']) if c['kind']=='path' else None)))
    A=Matrix([[2,-1],[-1,2]]); s=[0,0]; t=[1,1]; c=Lattice(A).query(s,t)
    assert c['kind']=='path' and not buffered_certificate(A,s,t,c['counts']) and all(min(v)<0 for _,_,_,v in oriented(A,[1,1])) and all(min(v)<0 for _,_,_,v in oriented(A,[-1,-1]))
    # Large compressed certificate; do not expand.
    A=Matrix([[2,-1],[-1,2]]); k=10**30; s=[2,2]; t=[k+2,k+2]; c=Lattice(A).query(s,t)
    assert buffered_certificate(A,s,t,c['counts'])
    large=dict(A=A.tolist(),s=s,t=t,certificate=c,buffer=buffer(A,c['counts']),moves=sum(abs(z) for z in c['counts']))
    elapsed=perf_counter()-start
    out=dict(seed=20261211,counts=dict(stats),examples=examples,large=large,seconds=elapsed)
    with open('results.json','w') as f: json.dump(out,f,indent=2,default=int)
    print(json.dumps(out,indent=2,default=int))
if __name__=='__main__':run()
