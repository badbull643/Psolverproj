from functools import cache
from time import perf_counter
from collections import Counter
import resource,json
start=perf_counter()
N=16;M=65535
Q=[sum(1<<x for x in range(N) if x&i) for i in (1,2,4,8)]
def flip(f,i):
 b=1<<i
 return ((f&Q[i])>>b)|((f&~Q[i])<<b)
def children(f,m):
 i=(m&-m).bit_length()-1
 a=f
 for j in range(4):
    if m>>j&1 and j!=i:a=(a&~Q[j])*(1+(1<<(1<<j)))
 return (a&~Q[i])*(1+(1<<(1<<i))),((a&Q[i])>>(1<<i))*(1+(1<<(1<<i)))
@cache
def classes(f):
 c=Counter()
 for i in range(4):
    d=f^flip(f,i)
    if d:c[d]|=1<<i
 return list(c.values())
@cache
def walsh(f):
 v=[1-2*(f>>x&1) for x in range(16)]
 for b in (1,2,4,8):
    for x in range(16):
        if not x&b:v[x],v[x+b]=v[x]+v[x+b],v[x]-v[x+b]
 return [i for i,x in enumerate(v) if x]
for w in [[1]*4,[1,2,3,4]]:
 price=[sum(x for i,x in enumerate(w) if m>>i&1) for m in range(16)]
 @cache
 def degree(f):return max(price[m] for m in walsh(f))
 @cache
 def opt(f,block):
    if f in (0,M):return 0
    moves=classes(f) if block else [1<<i for i in range(4) if flip(f,i)!=f]
    return min(price[m]+max(opt(a,block) for a in children(f,m)) for m in moves)
 stats=Counter();examples={}
 for f in range(0,M+1,2):
    d=degree(f);o=opt(f,False);assert d<=o==opt(f,True)
    stats['functions']+=1;stats['tight']+=d==o
    G=classes(f);stats['group']+=any(m.bit_count()>1 for m in G)
    for i in range(4):
        for j in range(i):
            mask=(1<<i)|(1<<j)
            assert (flip(flip(f,i),j)==f)==all((x&mask) in (0,mask) for x in walsh(f))==((flip(f,i)^f)==(flip(f,j)^f))
    for m in G:
        a,b=children(f,m);e=max([price[x] for x in walsh(f) if not x&m],default=-100)
        assert max(degree(a),degree(b))+price[m]==max(d,e+price[m])
        stats['moves']+=1
        if e+price[m]<=d:
            stats['eligible']+=1
            if d==o and price[m]+max(opt(a,False),opt(b,False))>d:
                stats['false_positive']+=1;examples.setdefault('first',[f,m,d,a,b,opt(a,False),opt(b,False)])
                if m.bit_count()>1:examples.setdefault('group',[f,m,d,a,b,opt(a,False),opt(b,False)])
 print(w,stats,examples,opt.cache_info(),flush=True)
print(perf_counter()-start,resource.getrusage(0).ru_maxrss)
