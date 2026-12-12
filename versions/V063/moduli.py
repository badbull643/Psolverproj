"""Simultaneous least modulus searches. No supplied candidate modulus."""
from common import *
from math import gcd
from collections import Counter
C=32;LIMIT=10000
def direct():
    work=Counter();out=[]
    for m in range(2,LIMIT+1,2):
        work['candidates']+=1
        # If u = -d^2 modulo m is positive odd and <=4c−1 then k=4c−u is a counterexample.
        # As m is even and d odd, zero cannot occur. Use symmetry d <-> m−d.
        u=m
        for d in range(1,m//2+1,2):
            work['squares']+=1;u=min(u,(-d*d)%m)
            if u<4*(len(out)+1):break
        while len(out)<C and u>4*(len(out)+1):out.append(m)
        if len(out)==C:break
    return out,dict(work)
def decompose(m):
    q=2
    while q*q<=m:
        if m%q==0:
            v=1
            while m%q==0:v*=q;m//=q
            yield v
        q+=1 if q==2 else 2
    if m>1:yield m
def local():
    work=Counter();out=[];D={};records=[]
    for m in range(2,LIMIT+1,2):
        work['candidates']+=1;items=list(decompose(m));occ=0
        for v in items:
            if v not in D:
                R=range(1,v,2) if v%2==0 else range(v//2+1)
                z={a*a%v for a in R}
                work['squares']+=len(R);work['masks']+=1
                D[v]=sum(1<<i for i in range(2*C) if (-(2*i+1))%v not in z)
                work['tests']+=2*C
            occ|=D[v];work['union']+=1
            need=2*(len(out)+1)
            if occ&((1<<need)-1)==(1<<need)-1 and need==2*C:break
        while len(out)<C and (occ+1)%(1<<(2*(len(out)+1)))==0:
            c=len(out)+1;out.append(m)
            records.append(dict(c=c,m=m,k=4*c+1,factors=items,blocked={v:[2*j+1 for j in range(2*c) if D[v]>>j&1] for v in items}))
        if len(out)==C:break
    return out,dict(work),records
def alt():
    # Fixed new question. Least even modulus divisible by 4 in a unit progression
    # p=a (mod M), a=1 mod 4, excluding every positive k < 13 for c=1.
    count=checks=0
    for m in range(4,LIMIT+1,4):
        for a in range(1,m,4):
            if gcd(a,m)!=1:continue
            count+=1;inv=pow(a,-1,m)
            K=[((d*d+4)*inv)%m for d in range(1,m,2)]
            checks+=len(K)
            if min(K)>=13:return dict(m=m,a=a,least=min(K),pairs=count,squares=checks)
def run():
    t=now();A,W=direct();s=now();B,V,R=local();e=now()
    assert A==B and len(A)==C
    for c,m in enumerate(A,1):
        assert min((d*d+4*c)%m for d in range(1,m,2))==4*c+1
    save('cover.json',R);save('work.json',dict(direct=W,local=V));print(A);print(W,V)
    table('moduli.csv',[dict(c=q['c'],modulus=q['m'],bound=q['k'],powers=' '.join(map(str,q['factors']))) for q in R])
    b=now();o=alt();end=now();print(o);save('progression.json',o)
    save('moduli_ns.json',dict(direct=s-t,local=e-s,alt=end-b))
if __name__=='__main__':run()
