# Retrospective lower bounds at a supplied target, on gap cases only
from engine import *
import json,resource
t=perf_counter();tables=json.load(open('tables.json'))
@cache
def degree(f,V,w):
    h=list(f)
    for j in range(len(V)):
        for x in range(len(f)):
            if x>>j&1:h[x]-=h[x^(1<<j)]
    return max((sum(w[i] for j,i in enumerate(V) if x>>j&1) for x,a in enumerate(h) if a),default=0)
def refute(f,V,w,B,b,active,h):
    if degree(f,V,w)>b:return True
    if h==0 or not V:return False
    for j,i in enumerate(V):
        if active and any(u in B for u in V) and i not in B:continue
        W=V[:j]+V[j+1:]
        if all(not refute(*prune(a,W),w,B,b-w[i],i in B,h-1) for a in split(f,(j,))[1]):return False
    return True
for p in ['four','seven']:
 Z=Counter()
 for s,w,d,z,E,*_ in map(json.loads,open(p+'.jsonl')):
    if not E:continue
    w=tuple(w);F=bytes(tables[s]) if p=='seven' else bytes(int(s)>>i&1 for i in range(16))
    a,V=prune(F,tuple(range(len(w))))
    for B,v,q,P,l in E:
        for h in range(1,4):
            if refute(a,V,w,B,d,False,h):break
        else:h=4
        Z[sum(w),h]+=1
        if s=='2022' and B==[0,1]:print(s,w,h)
 print(p,Z,flush=True)
print(degree.cache_info(),perf_counter()-t,resource.getrusage(0).ru_maxrss)
