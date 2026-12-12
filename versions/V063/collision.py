"""Count pairwise residue coincidences and check their integer determinant budget."""
from common import *
from itertools import permutations,product,combinations
from collections import Counter
from math import log,sqrt
def val(f,x):
    r=0
    for c in reversed(f):r=r*x+c
    return r
# Monic polynomials listed constant coefficient first.
polys=[('x2+1',(1,0,1),10),('x2+5',(5,0,1),10),('x2-2',(-2,0,1),10),('x3-2',(-2,0,0,1),5),('x4+x+1',(1,1,0,0,1),4),('x2-1',(-1,0,1),10)]
def detnorm(f,a):
    d=len(a);cols=[a]
    for j in range(d-1):
        v=cols[-1];cols.append(tuple((v[i-1] if i else 0)-v[-1]*f[i] for i in range(d)))
    tot=0
    for perm in permutations(range(d)):
        z=1
        for i,k in enumerate(perm):
            z*=cols[i][k]*(-1)**sum(h>k for h in perm[:i])
        tot+=z
    return tot
def census(name,f,K):
    d=len(f)-1;V=list(product(range(K),repeat=d));M=len(V)
    roots=[(p,r) for p in primes(M) for r in range(p) if val(f,r)%p==0]
    t=now()
    def buckets(p,r):return Counter(val(v,r)%p for v in V)
    hist=[sum(c*(c-1) for c in buckets(p,r).values()) for p,r in roots]
    t1=now()
    ref=[0]*len(hist);multiplicity=zeros=peak=0
    memo={}
    for v,w in combinations(V,2):
        a=tuple(i-j for i,j in zip(v,w))
        if a not in memo:memo[a]=abs(detnorm(f,a))
        D=memo[a];peak=max(peak,D)
        if not D:zeros+=2
        if d==2:assert D==abs(a[0]**2+f[0]*a[1]**2)
        b=1;last=-1;rep=False
        for j,(p,r) in enumerate(roots):
            if val(a,r)%p==0:
                ref[j]+=2;b*=p;rep|=last==p;last=p
        if rep:multiplicity+=2
        assert D%b==0
    end=now()
    assert ref==hist
    assert all(tot*p>=M*M-M*p for (p,r),tot in zip(roots,hist))
    assert bool(zeros)==(name=='x2-1')
    return dict(poly=name,side=K,points=M,channels=len(roots),ordered_pairs=M*(M-1),group_evaluations=len(roots)*M,pair_evaluations=len(roots)*M*(M-1)//2,hits=sum(hist),repeat_pairs=multiplicity,zero_norm_pairs=zeros,peak=peak),[t1-t,end-t1]
def frequencies(f,N):
    b=[abs(val(f,i)) for i in range(1,N+1)]
    assert min(b)>0
    out=[]
    for B in [N,int(N*sqrt(log(N))),int(N*log(N))]:
        # Strip all primes up to the specified integer bound.
        z=b.copy()
        for p in primes(B):
            for i,a in enumerate(z):
                if a%p==0:
                    while a%p==0:a//=p
                    z[i]=a
        out.append(sum(x>1 for x in z))
    return out
if __name__=='__main__':
    t=now();T={};R=[];F=[]
    for name,f,k in polys:
        r,T[name]=census(name,f,k);R.append(r);print(r,flush=True)
    h=now()
    for name,f,k in polys[:-1]:
        for N in (100,500,2000):
            c=frequencies(f,N)
            F.append(dict(poly=name,N=N,above_N=c[0],above_N_sqrtlog=c[1],above_N_log=c[2]))
    table('collisions.csv',R);table('frequency.csv',F);save('collision_ns.json',dict(phases=T,strip=now()-h,total=now()-t))
