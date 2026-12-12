from math import gcd,prod
from itertools import combinations
from random import Random
from extra import permute,certificate
from recover import powers,Counter,divide
from fit import now,write,check
from score import table
def design(n):
    p=next(i for i in range(2,n+1) if n%i==0)
    q=p
    while n%(p*q)==0:q*=p
    r=Random(625500+n);pool=list(range(n));r.shuffle(pool);S=[]
    for a in pool:
        if all(gcd(a-b,n)==1 for b in S):S.append(a)
        if len(S)==p:break
    if len(S)<p:S=list(range(p))
    assert all(gcd(a-b,n)==1 for a,b in combinations(S,2))
    return p,q,S
def test(n,p,q,S):
    # Lagrange leading coefficient and direct residue checks.
    coef=[pow(prod(a-b for b in S if b!=a),-1,q) for a in S]
    vals=[pow(t,p-1,q) for t in range(n)]
    assert (sum(coef)-1)*sum(vals)%q
    assert all((sum(b*vals[(y+a*x)%n] for a,b in zip(S,coef))-vals[x])%q==0 for x in range(n) for y in range(n))
    # Omit one slope and exhibit every line once.
    k=next(j for j in range(n) if all(gcd(a+j,n)==1 for a in S[:-1]))
    assert all(len({(a*x+k*x)%n for x in range(n)})==n for a in S[:-1])
    return k
def degree(v,m):
    for i in range(len(v)+1):
        v=[(v[(j+1)%len(v)]-v[j])%m for j in range(len(v))]
        if not any(v):return i
    return -1
def main():
    T=[];P=[];R=[];t0=now()
    for n in range(2,81):
        p,q,S=design(n);k=test(n,p,q,S)
        if n not in (5,7,11,13,25,35):continue
        t=now();size=n*(p+1)
        order,A=permute(size,[[x]+[j*n+(y+a*x)%n for j,a in enumerate(S,1)] for x in range(n) for y in range(n)],500+n)
        U=(1<<size)-1;h,s=certificate(size,A);work=s['work'];tried=[]
        if s['status']=='growth cap':
            L=[sum(1<<j for j,a in enumerate(A) if a>>u&1) for u in range(size)]
            for b,e in powers(32):
                C=Counter();h=divide(U,L,(1<<len(A))-1,C,b,e)
                work+=sum(C[z] for z in ('init','entries','inspect'));tried.append(b**e)
                if h:break
        assert h and h[1]==q
        bill=check(size,A,['no',{U:h}]);w=[h[2][j] for j in order]
        deg=[degree(w[j*n:j*n+n],q) for j in range(p+1)]
        assert set(deg)=={p-1}
        R.append(dict(n=n,slopes=str(S),p=p,m=h[1],degree=p-1,integer=s['status'],peak=s['peak'],fallback=str(tried),work=work,verify=bill))
        print(R[-1],flush=True)
        P.append(dict(perm=order,sets=A,proof=h));T.append(now()-t)
    print('symbolic and cover checks',79)
    table('directions.csv',R);write('higher.json',P);write('directions_ns.json',dict(times=T,total=now()-t0))
if __name__=='__main__':main()
