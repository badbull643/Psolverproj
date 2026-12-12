"""Exact Bellman baseline. All objective values are sums over live sites."""
from data import *
from audit import table
from functools import lru_cache
def solve(H,n):
    m=len(H);N=1<<n;U=N-1;M=(1<<m)-1
    # Bit i*m+j at D iff some readable check combination distinguishes i from j.
    sep=[0]*N
    for t,w in enumerate(span(H)):
        sep[w]|=sum((M^t if t>>i&1 else t)<<(i*m) for i in range(m))
    for j in range(n):
        b=1<<j
        for start in range(b,N,2*b):
            for s in range(start,start+b):sep[s]|=sep[s-b]
    count=Counter()
    @lru_cache(None)
    def dp(D,V):
        if not V&(V-1):return (0,0,(H[V.bit_length()-1]&~D).bit_count(),0)
        k=V.bit_count();i=(V&-V).bit_length()-1
        bestL=bestT=m*(n+1);p=q=0
        rem=U^D
        while rem:
            b=rem&-rem;rem-=b
            W=D|b;A=V&(sep[W]>>(m*i))
            l,_,v,_=dp(W,V^A)
            if A:
                a,_,c,_=dp(W,A)
                l+=a;v+=c
            if k+l<bestL:bestL=k+l;p=b
            if k+v<bestT:bestT=k+v;q=b
        count['evals']+=n-D.bit_count()
        return bestL,p,bestT,q
    L,_,T,_=dp(0,M)
    # Replay both optima with direct readable-mask predicates.
    S=span(H);paths=[]
    for key,c,which in [('loc',1,L),('cert',3,T)]:
        cost=0
        for i in range(m):
            V=M;D=0;path=[]
            while V&(V-1):
                b=dp(D,V)[c];assert b and not D&b
                D|=b;path.append(b)
                for t,w in enumerate(S):
                    if not w&~D:V&=t if t>>i&1 else ~t
            assert V==1<<i
            extra=(H[i]&~D).bit_count()
            cost+=len(path)+(extra if c==3 else 0)
            paths.append(dict(objective=key,site=i,path=path,extra=extra))
        assert cost==which
    result=dict(opt_loc=L/m,opt_cert=T/m,states=dp.cache_info().currsize,actions=count['evals'])
    dp.cache_clear()
    return result,paths
if __name__=='__main__':
    R=[];paths=[];dur=[]
    for a in read('inputs.json'):
        t=now();row,p=solve(a['H'],a['n']);dur.append(now()-t)
        R.append(dict(family=a['name'],rep=a['rep'],**row));paths.append(p)
        if a['rep']==0:print(R[-1],flush=True)
    table('opt.csv',R);write('optimal.json',paths);write('rawdp_ns.json',dur)
