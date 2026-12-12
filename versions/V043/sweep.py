from search import *
from itertools import product,permutations
if __name__=='__main__':
 start=perf_counter()
 for w in [(1,)*5,(1,2,3,4,5)]:
    free=sum(w)==5
    def transforms(n):
        for p in (permutations(range(n)) if free else [tuple(range(n))]):
            for b in range(1<<n):yield tuple(sum((x>>j&1)<<i for i,j in enumerate(p))^b for x in range(1<<n))
    def norm(g):
        D={}
        return tuple(D.setdefault(i,len(D)) for i in g)
    G=sorted({min(norm([g[i] for i in p]) for p in transforms(3)) for g in product(range(3),repeat=8) if len(set(g))==3 and norm(g)==g})
    R=sorted({min(tuple(sum(((v>>j&1)^c)<<i for i,j in enumerate(p)) for v in r) for p in transforms(2) for c in (0,1)) for r in permutations(range(16),3)})
    print(w,len(G),len(R),flush=True)
    H=Counter()
    with open('sweep'+str(sum(w))+'.jsonl','w') as out:
        for g in G:
            for r in R:
                F=bytes(r[g[x%8]]>>(x//8)&1 for x in range(32))
                d,z,E,*t=study(F,w,[(0,1,2)]);H.update(z)
                print(json.dumps([g,r,d,E,t]),file=out)
                if E and E[0][1][1]>d and H['need2']==1:print('first',g,r,d,E,flush=True)
    print(H,perf_counter()-start,resource.getrusage(0).ru_maxrss,flush=True)
