"""Independent full subset/partition pruning reference, no witness trees.
Run after compiling exact_five.cpp. All singleton incidence encodings plus
all four-vertex 3-edge patterns after first-set symmetry are checked where
specified; seeded mixed-size sample for n=4..6.
"""
import itertools as it, random, subprocess, pathlib, functools
ROOT=pathlib.Path(__file__).resolve().parent
WORDS=list(it.product('PQ',repeat=3))
@functools.lru_cache(None)
def universe(n):
    E=list(it.combinations(range(n),2)); ix={e:i for i,e in enumerate(E)}
    X=[sum(1<<j for j,(a,b) in enumerate(E) if x>>a&1 and x>>b&1) for x in range(1<<n)]
    parts=[]
    def rec(p):
        if len(p)==n:
            parts.append(sum(1<<j for j,(a,b) in enumerate(E) if p[a]==p[b]));return
        for a in range(max(p,default=-1)+2):rec(p+[a])
    rec([])
    return E,ix,X,parts
@functools.lru_cache(None)
def neighbours(n,mask):
    E,ix,X,Q=universe(n); pq=[0]*len(X);qp=[0]*len(Q)
    for i,x in enumerate(X):
        for j,q in enumerate(Q):
            z=x&q
            if z and not z&~mask:pq[i]|=1<<j;qp[j]|=1<<i
    return pq,qp

def reference(sets):
    V=sorted({v for s in sets for e in s for v in e});ren={v:i for i,v in enumerate(V)};n=len(V)
    E,ix,X,Q=universe(n)
    masks=[sum(1<<ix[tuple(sorted((ren[a],ren[b])))] for a,b in s) for s in sets]
    R=[neighbours(n,m) for m in masks]; answer=0
    for w,word in enumerate(WORDS):
        p=(1<<len(X))-1;q=(1<<len(Q))-1
        for j,c in enumerate(word):
            pq,qp=R[j]
            if c=='P':q=sum(1<<i for i,z in enumerate(qp) if q>>i&1 and z&p)
            else:p=sum(1<<i for i,z in enumerate(pq) if p>>i&1 and z&q)
        if not any(p>>i&1 and z&q for i,z in enumerate(R[3][0])):answer|=1<<w
    return answer

def singleton_cases(es=(),n=0):
    if len(es)==4:yield [(e,) for e in es];return
    for a in range(n):
        for b in range(a+1,n):yield from singleton_cases(es+((a,b),),n)
    for a in range(n):yield from singleton_cases(es+((a,n),),n+1)
    yield from singleton_cases(es+((n,n+1),),n+2)

def cases():
    yield from singleton_cases()
    # Exhaustive 4-vertex universe, all ordered 2-edge sets (15^4).
    E=list(it.combinations(range(4),2));two=list(it.combinations(E,2))
    yield from it.product(two,repeat=4)
    rng=random.Random(20261210)
    for n in (4,5,6):
        E=list(it.combinations(range(n),2))
        for _ in range(500):yield [tuple(rng.sample(E,rng.randint(1,4))) for i in range(4)]
    yield [((0,1),(0,2),(0,3)),((0,1),(0,2),(1,2)),((0,1),(1,2),(1,3)),((2,3),(2,4),(2,5))]

if __name__=='__main__':
    cs=list(cases()); lines=[' '.join(str(x) for s in sets for x in (len(s),*(v for e in s for v in e))) for sets in cs]
    proc=subprocess.run([str(ROOT/'exact_five'),'check'],input='\n'.join(lines)+'\n',text=True,capture_output=True,check=True)
    actual=list(map(int,proc.stdout.split()));assert len(actual)==len(cs)
    for i,(ss,a) in enumerate(zip(cs,actual)):
        b=reference(ss)
        if a!=b:raise AssertionError((i,ss,a,b))
    print('Independent full-type checks:',len(cs));print('Disagreements: 0');print('Six-vertex construction feasible words mask:',actual[-1])
