"""Independent checks of training choices, order identity and the delay construction."""
import json,csv,math
from itertools import product,permutations,combinations
from functools import lru_cache
from time import perf_counter_ns as now
from fractions import Fraction
from pathlib import Path
def load(f):return json.loads(Path(f+'.json').read_text())
def check_orders():
    count=0
    for c in product((1,2),repeat=4):
        for w in product(range(4),repeat=4):
            def expense(p):
                s=z=0
                for i in p:
                    z+=c[i];s+=w[i]*z
                return s
            assert min(expense(p) for p in permutations(range(4)))==sum(c[i]*w[i] for i in range(4))+sum(min(c[i]*w[j],c[j]*w[i]) for i,j in combinations(range(4),2))
            count+=1
    print('all orders checked',count)
def delayed(d,k):
    # common has mass 1-1/k, rare is uniform on 2^d sites, clue j = bit j on rare
    K=1<<d;c=2*k;total=K*k
    @lru_cache(None)
    def dp(S,X,canask,interleaved):
        if not S:return 0
        # X is the set of possible d-bit strings. Common target contributes k-1 per string.
        mass=sum(((k-1) if 0 in S else 0)+(i+1 in S) for i in X)
        if mass==0:return 0
        vals=[c*mass+dp(S-{i},X,canask and interleaved,interleaved) for i in S]
        if canask:
            for j in range(d):
                T=frozenset(i for i in X if i>>j&1)
                if T and T!=X:vals.append(mass+dp(S,T,True,interleaved)+dp(S,X-T,True,interleaved))
        return min(vals)
    a,b=[Fraction(dp(frozenset(range(K+1)),frozenset(range(K)),True,h),total) for h in (False,True)]
    assert a==c+2+d and b==c+2+Fraction(d,k)
    print('delayed',d,k,'upfront',a,'interleaved',b,'gap',a-b)
    dp.cache_clear()
def bill(tree,x,y,C):
    s=0
    while len(tree)==3:
        j,l,r=tree
        tree=r if x&(1<<j) else l
        s+=1
    return s+sum(c for i,c in enumerate(C) if tree[i]*C[y]>tree[y]*c or (tree[i]*C[y]==tree[y]*c and i<=y))
def fit_audit():
    D=load('examples');P=load('locked');A=load('truth');cases=list(csv.DictReader(open('cases.csv')))
    keys={(r['family'],int(r['rep']),int(r['n']),r['arm']):float(r['total']) for r in cases}
    checks=0;held=0
    for j,p in enumerate(P):
        a=A[j//2];d=D[j//2];n=(128,1024)[j%2];C=d['cost'];T=p['models']
        v={name:sum(bill(tree,x,y,C) for x,y in d['select'][:n//2]) for name,tree in T.items()}
        assert v==p['validation'] and min(v.values())==v[p['choice']['pick']]
        checks+=len(v)
        for arm in ('guard','info'):
            tr=T[p['choice'][arm]]
            cost=sum(z*bill(tr,x,i,C) for x,w in a['worlds'] for i,z in enumerate(w))
            assert cost/65536==keys[a['family'],a['rep'],n,arm]
            held+=1
        if j%24==1:
            # Independent dynamic program over lists of training indices. No bitset tables.
            L=d['fit'][:n]
            @lru_cache(None)
            def recurse(key):
                I=[(x,y) for x,y in L if all((x>>h)&1==b for h,b in key)]
                cnt=[sum(y==i for x,y in I) for i in range(8)]
                best=sum(bill([v+1 for v in cnt],0,y,C) for x,y in I)
                if len(key)<3 and I:
                    for h in set(range(12))-set(h for h,b in key):
                        if len({(x>>h)&1 for x,y in I})==1:continue
                        best=min(best,len(I)+sum(recurse(tuple(sorted(key+((h,b),)))) for b in (0,1)))
                return best
            assert recurse(())==sum(bill(T['cost'],x,y,C) for x,y in L)
            recurse.cache_clear()
    print('candidate validation totals',checks,'full-distribution rechecks',held,'fit Bellman checks',8)
if __name__=='__main__':
    t=now()
    check_orders()
    for d,k in product((1,2,3),(3,8,64)):delayed(d,k)
    fit_audit()
    Path('audit_ns.json').write_text(str(now()-t)+'\n')
