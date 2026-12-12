import json,random,time,resource
from collections import Counter
from functools import cache,reduce
from operator import and_,or_
from finite import transform
t=time.perf_counter();rng=random.Random(3804);D=[];stats=Counter()
for d in range(3,7):
    N=1<<d;M=(1<<N)-1;n=d+2
    for j in range(60):
        L=[1<<i for i in range(d)]+rng.sample([v for v in range(N) if v.bit_count()>1],2)
        rng.shuffle(L);shift=rng.randrange(1<<n)
        w=[1 if j%2==0 else rng.randint(1,3) for _ in L]
        Q=[sum(1<<x for x in range(N) if ((v&x).bit_count()+(shift>>i&1))%2) for i,v in enumerate(L)]
        def tree(k):
            if not k or rng.random()<.15:return rng.choice([M,0])
            z=rng.choice(Q)
            return (z&tree(k-1))|((M^z)&tree(k-1))
        f=tree(d) if j%4>=2 else rng.getrandbits(N)
        @cache
        def solve(S):
            if not S&f or S&f==S:return 0,0
            vals=[(w[i]+max(solve(S&q)[0],solve(S&~q)[0]),1<<i) for i,q in enumerate(Q) if S&q and S&~q]
            b=min(v for v,q in vals)
            return b,sum(q for v,q in vals if v==b)
        opt,roots=solve(M);solve.cache_clear()
        P=transform([(f>>x)&1 for x in range(N)])
        R={}
        for m in range(1<<n):
            v=c=0
            for i,l in enumerate(L):
                if m>>i&1:v^=l;c+=w[i]
            if v not in R or R[v][0]>c:R[v]=[c,[]]
            if R[v][0]==c:R[v][1].append(m)
        B=max(R[s][0] for s,a in P)
        H=[R[s][1] for s,a in P if R[s][0]==B]
        allowed=reduce(and_,[reduce(or_,V) for V in H])
        naive=reduce(and_,[V[0] for V in H])
        assert B<=opt
        if opt==0:stats['constant']+=1
        elif B==opt:
            assert roots&~allowed==0
            stats['tight']+=1;stats['exact_root_set']+=int(roots==allowed)
            stats['naive_loses_root']+=int(bool(roots&~naive))
            stats['naive_loses_all']+=int(not roots&naive)
        else:stats['gap']+=1
        D.append([d,L,shift,w,f,opt,roots,B,allowed,naive])
print(stats,time.perf_counter()-t,resource.getrusage(0).ru_maxrss)
json.dump(D,open('quotient.json','w'))
