"""Independent full subset/partition comparison for the five-nonterminal checker."""
import itertools as it,random,subprocess,pathlib,functools
ROOT=pathlib.Path(__file__).resolve().parent
WORDS=list(it.product('PQ',repeat=4))
@functools.lru_cache(None)
def universe(n):
    E=list(it.combinations(range(n),2));ix={e:i for i,e in enumerate(E)}
    X=[sum(1<<j for j,(a,b) in enumerate(E) if x>>a&1 and x>>b&1) for x in range(1<<n)]
    parts=[]
    def rec(p):
        if len(p)==n:
            parts.append(sum(1<<j for j,(a,b) in enumerate(E) if p[a]==p[b]));return
        for a in range(max(p,default=-1)+2):rec(p+[a])
    rec([]);return E,ix,X,parts
@functools.lru_cache(maxsize=4096)
def neighbours(n,mask):
    E,ix,X,Q=universe(n);pq=[0]*len(X);qp=[0]*len(Q)
    for i,x in enumerate(X):
        for j,q in enumerate(Q):
            z=x&q
            if z and not z&~mask:pq[i]|=1<<j;qp[j]|=1<<i
    return pq,qp

def reference(sets):
    V=sorted({v for s in sets for e in s for v in e});ren={v:i for i,v in enumerate(V)};n=len(V)
    E,ix,X,Q=universe(n)
    masks=[sum(1<<ix[tuple(sorted((ren[a],ren[b])))] for a,b in s) for s in sets]
    R=[neighbours(n,m) for m in masks];answer=0
    for w,word in enumerate(WORDS):
        p=(1<<len(X))-1;q=(1<<len(Q))-1
        for j,c in enumerate(word):
            pq,qp=R[j]
            if c=='P':q=sum(1<<i for i,z in enumerate(qp) if q>>i&1 and z&p)
            else:p=sum(1<<i for i,z in enumerate(pq) if p>>i&1 and z&q)
        if not any(p>>i&1 and z&q for i,z in enumerate(R[4][0])):answer|=1<<w
    return answer

def cases():
    # all ordered five-tuples of nonempty edge sets on three vertices
    E=list(it.combinations(range(3),2));sets=[s for k in range(1,4) for s in it.combinations(E,k)]
    yield from it.product(sets,repeat=5)
    rng=random.Random(20261210)
    for n in (4,5,6):
        E=list(it.combinations(range(n),2))
        for _ in range(300):yield [tuple(rng.sample(E,rng.randint(1,min(7,len(E))))) for i in range(5)]

def batch(cs):
    lines=[' '.join(str(x) for s in sets for x in (len(s),*(v for e in s for v in e))) for sets in cs]
    proc=subprocess.run([str(ROOT/'six_search'),'check'],input='\n'.join(lines)+'\n',text=True,capture_output=True,check=True)
    return list(map(int,proc.stdout.split()))
if __name__=='__main__':
    cs=list(cases());actual=batch(cs);assert len(actual)==len(cs)
    for i,(ss,a) in enumerate(zip(cs,actual)):
        b=reference(ss)
        if a!=b:raise AssertionError((i,ss,a,b))
    print('Full-type comparisons:',len(cs),'disagreements: 0')
    # T25 construction for r=6, plus label-shifted version reaching bit 69.
    A=[tuple(it.combinations(range(4),2))]+[tuple((j,f) for f in range(4,10)) for j in range(4)]
    B=[tuple((a+60,b+60) for a,b in s) for s in A]
    print('T25 masks (normal, high-bit shifted):',batch([A,B]));assert all(m & (1<<7) for m in batch([A,B]))
    # Random 7-edge support patterns at n=5,6,7,8,10,15 and mutations of T25.
    rng=random.Random(7212026);randoms=[]
    for n in (5,6,7,8,10,15):
        E=list(it.combinations(range(n),2))
        for _ in range(1000):randoms.append([tuple(rng.sample(E,7)) for i in range(5)])
    E=list(it.combinations(range(10),2))
    for _ in range(1000):
        sets=[]
        for s in A:
            k=rng.randrange(3);base=rng.sample(s,6-k);sets.append(tuple(base+rng.sample([e for e in E if e not in base],7-len(base))))
        randoms.append(sets)
    masks=batch(randoms);print('Exploratory d=7 cases:',len(masks),'successful:',sum(bool(m) for m in masks));assert len(masks)==len(randoms)
    for s,m in zip(randoms,masks):
        if m:print('counterexample:',s,m)
