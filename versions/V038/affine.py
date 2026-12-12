import random,time,json,resource,itertools
from functools import cache,reduce
from operator import and_
from collections import Counter
rng=random.Random(3803);clock=time.perf_counter
def create(n):
    D=[0]
    while len(D)<(1<<(n-2)):
        v=rng.randrange(1,1<<n)
        if v not in D:D+=[x^v for x in D]
    a=rng.randrange(1<<n)
    return [x^a for x in D]
def optimise(n,D,Y,w,kind,mode):
    start=clock();stats=Counter()
    def ans(y):return 1<<y if kind==0 else (y if y else 8)
    def parts(X,I):
        z={}
        for x in X:z.setdefault(x&I,[]).append(x)
        return z
    @cache
    def go(X):
        stats['states']+=1
        mask=reduce(and_,(ans(Y[x]) for x in X))
        if mask:return 0,(mask&-mask).bit_length()-1
        S={Y[x] for x in X};best=999;tr=None
        active=[i for i in range(n) if any((x^X[0])>>i&1 for x in X)]
        choices=[]
        for k in range(1,1+(len(active) if mode else 1)):
            for I in itertools.combinations(active,k):
                v=sum(1<<i for i in I)
                if any(v&q==q for q in choices):continue
                stats['examined']+=1
                if mode:
                    H=[x for x in X if (x^X[0])&v==0]
                    if len({Y[x] for x in H})==len(S):continue
                choices.append(v)
                z=sum(w[i] for i in I)
                if z>=best:continue
                p=parts(X,v);branch={};value=z
                for y,U in p.items():
                    if mode:assert 2*len({Y[x] for x in U})==len(S)
                    val,leaf=go(tuple(U));branch[y]=leaf;value=max(value,z+val)
                    if value>=best:break
                if value<best:best=value;tr=(v,branch)
        assert tr
        return best,tr
    v,P=go(tuple(D));dt=clock()-start
    peak=0
    for x in D:
        p=P;z=0;known=0
        while type(p)==tuple:
            q,H=p;assert not known&q;known|=q;p=H[x&q]
            z+=sum(a for i,a in enumerate(w) if q>>i&1)
        assert (1<<p)&ans(Y[x])
        peak=max(peak,z)
    assert peak==v
    go.cache_clear()
    return [v,P,dt,stats]
t=clock();out=[]
for n in [5,6,7]:
    for j in range(30):
        D=create(n);w=[rng.randrange(1,5) for _ in range(n)]
        L=[rng.randrange(1,1<<n) for _ in range(1+j%3)]
        offset=rng.randrange(1<<len(L))
        Y={x:offset^sum(((x&v).bit_count()%2)<<i for i,v in enumerate(L)) for x in D}
        runs=[optimise(n,D,Y,w,j%2,m) for m in (0,1)]
        assert runs[0][0]==runs[1][0]
        out.append([n,D,L,offset,w,j%2,runs])
json.dump(out,open('affine.json','w'))
for m in [0,1]:
    R=[r[-1][m] for r in out]
    print(m,sum(a[2] for a in R),sum(a[3]['states'] for a in R),sum(a[3]['examined'] for a in R),sum(a[0]>0 for a in R),sum(a[0]>0 and a[1][0].bit_count()>1 for a in R))
print(clock()-t,resource.getrusage(0).ru_maxrss)
