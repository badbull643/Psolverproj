from time import perf_counter as clock
import json,resource
from functools import cache
def solve(a,w):
    start=clock();N=len(a);n=N.bit_length()-1
    qs=[(v,sum(1<<x for x in range(N) if (x&v).bit_count()%2)) for v in range(1,N) if w==0 or v.bit_count()==w]
    sets=[sum(1<<x for x,z in enumerate(a) if z>>i&1) for i in range(max(a).bit_length())]
    calls=0
    @cache
    def rec(S,d):
        nonlocal calls
        calls+=1
        if calls%1000==0 and clock()-start>20:raise TimeoutError
        for i,Y in enumerate(sets):
            if S&Y==S:return 1<<i
        if not d:return None
        seen=set()
        for v,M in qs:
            A=S&M;B=S^A
            if A and B and A not in seen:
                seen.update([A,B])
                l=rec(B,d-1)
                if l:
                    r=rec(A,d-1)
                    if r:return [v,l,r]
    tree=None;depth=None
    try:
        for d in range(n+1):
            tree=rec((1<<N)-1,d)
            if tree:
                depth=d;break
    except TimeoutError:depth='timeout'
    dt=clock()-start
    if tree:
        depths=[]
        for x,z in enumerate(a):
            q=tree;level=0
            while isinstance(q,list):
                v,l,r=q;level+=1
                assert not w or v.bit_count()==w
                q=r if (x&v).bit_count()%2 else l
            assert q&z
            depths.append(level)
        assert max(depths)==depth
    rec.cache_clear()
    return [depth,calls,dt,tree]
t=clock()
tables=json.load(open('tables.json'));o={}
for k in range(1,4):
    w=[1]+[1<<i for i in range(k) for _ in range(2)]
    tables['paired'+str(k)]=[x if 2*sum(v for i,v in enumerate(w) if x>>i&1)>sum(w) else x^((1<<len(w))-1) for x in range(1<<len(w))]
for s,a in tables.items():
    o[s]=[solve(a,w) for w in (0,1,2)]
    print(s,[x[0] for x in o[s]],[x[1] for x in o[s]])
json.dump(o,open('adapt.json','w'))
print([sum(v[i][2] for v in o.values()) for i in range(3)],clock()-t,resource.getrusage(0).ru_maxrss)
