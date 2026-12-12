import time,resource,random,json
import small,large
from functools import reduce
from operator import and_,xor
from pathlib import Path
api={}
exec(Path('large.py').read_text().split('def main')[0].replace("mode=='sat' and len(I)==4","mode in ('edge','sat') and len(I)==4"),api)
t=time.perf_counter();D=json.load(open('large.json'));E={}
for k,A in D.items():
    h,m=map(int,k.split('_'))
    st=time.perf_counter();P=api['plan'](A,'edge');dt=time.perf_counter()-st
    d,c=large.audit(A,P)
    assert (d,c)==(h-1,h*m)
    E[k]=[dt,d,c]
print('edge shortcut',sum(r[0] for r in E.values()))
A=D['4_1']
root=small.solve([A],7,4,4,'plain')[0]
assert list(root)==[reduce(and_,[v>>1 for v in A if (v>>1).bit_count()==4])]
print('4_1 roots',list(root))
# The third row is redundant. The first pair only needs bit zero.
R=[2,3,12]
assert not reduce(and_,[v>>1 for v in R if (v>>1).bit_count()==2])&1
assert 1 in small.solve([R],3,2,2,'bound')[0]
print('redundant',R)
rng=random.Random(3602)
def construct(k):
    if not k:return [6,7,21,28,24,16]
    a=construct(k-1);b=construct(k-1);n=len(a)-1
    for A in (a,b):
        j=rng.choice([i for i,x in enumerate(A) if x.bit_count()==k+2])
        A[j]|=1<<n
    return a+[x<<n if x.bit_length()<=n else ((x^(1<<n))<<n)|(1<<n) for x in b]
def bits(x):
    while x:
        y=x&-x;yield y;x-=y
def generate(k):
    a=construct(k);n=len(a)-1
    perm=[1<<i for i in range(n)];rng.shuffle(perm);rng.shuffle(a)
    A=[2*sum(perm[y.bit_length()-1] for y in bits(v))+rng.randrange(2) for v in a]
    A[-1]^=(reduce(xor,A)^1)
    assert reduce(xor,A)==1
    return A
def terminal(F,B):
    S=sorted(set(u for v in F.values() for u in bits(v>>1)))
    I=list(F)
    A=[sum(2<<j for j,v in enumerate(S) if v&(F[i]>>1))+(F[i]&1) for i in I]
    tree=small.solve([A],len(S),B,B,'bound',False)[0]
    def remap(tr):
        if isinstance(tr,list):return I[tr[0]]
        return [sum(x for j,x in enumerate(S) if tr['q']>>j&1)]+[remap(c) for c in tr['children']]
    return remap(tree)
def solve(F,B):
    if len(F)<=6:return terminal(F,B)
    Q=reduce(and_,[v>>1 for v in F.values() if (v>>1).bit_count()==B])
    assert Q.bit_count()==1
    groups={}
    for i,v in F.items():
        for j in bits((v>>1)&~Q):groups.setdefault(j,[]).append(i)
    L=[next(iter(F))];seen=set(L)
    for i in L:
        for j in bits((F[i]>>1)&~Q):
            for z in groups.pop(j,[]):
                if z not in seen:seen.add(z);L.append(z)
    assert 2*len(L)==len(F)
    t=[Q,None,None]
    for I in [L,sorted(set(F)-seen)]:
        z=reduce(xor,[F[i] for i in I]);assert z>>1==Q
        b=(z&1)^1
        t[1+b]=solve({i:F[i]^(Q*2+b) if (F[i]>>1)&Q else F[i] for i in I},B-1)
    return t
data={}
for k in [0,1,3,5,7]:
    st=time.perf_counter();A=generate(k);g=time.perf_counter()-st
    st=time.perf_counter();P=solve(dict(enumerate(A)),max((x>>1).bit_count() for x in A));dt=time.perf_counter()-st
    st=time.perf_counter();d,c=large.audit(A,P);vt=time.perf_counter()-st
    assert d==c==k+3 and len(small.span([x>>1 for x in A]))==len(A)-1
    assert P[0] not in [x>>1 for x in A]
    data[k]=[A,P,g,dt,vt];print('rec',k,len(A),P[0].bit_length()-1,d,c,g,dt,vt)
json.dump([E,data],open('extra.json','w'))
print(time.perf_counter()-t,resource.getrusage(0).ru_maxrss)
