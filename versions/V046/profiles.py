from functools import cache
from itertools import combinations
from collections import Counter
import time,json,resource,platform
@cache
def split(f,j):
 b=1<<j
 return tuple(bytes(v for x,v in enumerate(f) if x>>j&1==a) for a in (0,1))
def moves(f,w):
 for j,c in enumerate(w):
    a,b=split(f,j)
    if a!=b:yield c,a,b,w[:j]+w[j+1:]
@cache
def raw(f,w):
 if len(set(f))==1:return 0
 return min(c+max(raw(a,u),raw(b,u)) for c,a,b,u in moves(f,w))
@cache
def info(g,w):
 S=set(g)
 if len(S)==1:return (0,)*8
 R=[(c,info(a,u),info(b,u)) for c,a,b,u in moves(g,w)]
 live=[len(S)>2,len(S)>1]+[i in S for i in range(3)]+[i in S and j in S for i,j in combinations(range(3),2)]
 return tuple(min(c+max(a[k],b[k]) for c,a,b in R) if test else 0 for k,test in enumerate(live))
@cache
def two(h,v,i,j,c):
 return raw(bytes(x>>r&1 for x in h for r in [i,j]),(c,)+v)
@cache
def drop(g,w,h,v):
 S=sorted(set(g))
 if len(S)==1:return raw(bytes(x>>S[0]&1 for x in h),v)
 if len(S)==2:return two(h,v,*S,raw(g,w))
 return min(c+max(drop(a,u,h,v),drop(b,u,h,v)) for c,a,b,u in moves(g,w))
def tasks(name):
 for row in map(json.loads,open(name+'.jsonl')):
    if name=='stress':g,h,w,d,E,_=row
    else:
        g,r,d,E,_=row;w=[1]*5 if name=='sweep5' else list(range(1,6))
        h=[sum((x>>y&1)<<j for j,x in enumerate(r)) for y in range(4)]
    m=len(g).bit_length()-1
    yield bytes(g),tuple(w[:m]),bytes(h),tuple(w[m:]),d,E[0][1][0] if E else d
def key(g,w,h,v):return [list(g),list(w),list(h),list(v)]
def measure(g,w,h,v):
    p=info(g,w);r=p[0]
    l=max(two(h,v,i,j,t) for (i,j),t in zip(combinations(range(3),2),p[-3:]))
    q=drop(g,w,h,v)
    return p,l,q,raw(h,v)
if __name__=='__main__':
 t=time.perf_counter();print(platform.python_version(),platform.machine())
 for name in ['sweep5','sweep15','stress']:
    H=Counter();lookup={};ex={};a=time.perf_counter()
    with open(name+'.metrics','w') as out:
     for n,(g,w,h,v,d,z) in enumerate(tasks(name)):
        p,l,q,col=measure(g,w,h,v)
        assert len({tuple(x>>i&1 for x in h) for i in range(3)})==3
        assert l<=d<=q<=p[0]+l and col<=3*d
        H['n']+=1;H['lowerExact']+=l==d;H['dropExact']+=q==d;H['zeroExact']+=z==d
        H['drop1']+=100*q<=101*d;H['drop5']+=100*q<=105*d
        H['dropWorse']+=q>z;H['pairSlack']+=l<d
        rec=[n,d,z,*p,l,q,col]
        print(json.dumps(rec),file=out)
        K=(p,h,v)
        if K in lookup:
            old=lookup[K]
            for j,s in [(1,'cost'),(2,'zero'),(-2,'drop')]:
                if old[j]!=rec[j] and s not in ex:ex[s]=[old,rec]
        else:lookup[K]=rec
        for label,ratio in [('dropRatio',q/d),('lowerRatio',d/l)]:
            if label not in ex or ratio>ex[label][0]:ex[label]=[ratio,rec]
        if n%1000==999:
            for fun in [split,raw,info,two,drop]:fun.cache_clear()
    print(name,H,ex,time.perf_counter()-a,resource.getrusage(0).ru_maxrss,flush=True)
 print(time.perf_counter()-t)
