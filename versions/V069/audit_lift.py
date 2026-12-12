"""Separate checks of lower bounds, gate choices, false inferences, small finite census."""
import json,time
from collections import Counter
from itertools import combinations
from lift_data import extra
from audit import read
from pathlib import Path
def small(d):
    # Difference direction is the lowest bit. Enumerate every binary function of two
    # nonconstant linear forms. Each gives one equality mask on opposite cube edges.
    V=range(1<<d);U=range(1<<(d-1));ones=(1<<len(U))-1
    def bits(q,x):return ((q&x).bit_count()&1)
    cuts=set()
    for i,j in combinations(range(1,1<<d),2):
        for h in range(16):
            f=[(h>>(2*bits(i,x)+bits(j,x)))&1 for x in V]
            cuts.add(sum((f[x*2]==f[x*2+1])<<x for x in U))
    # Parity can also flip every derivative bit. Both choices occur in the library.
    assert {ones^u for u in cuts}==cuts
    dist={ones:0};Q=[ones]
    for u in Q:
        for c in cuts:
            if u&c not in dist:Q.append(u&c);dist[u&c]=dist[u]+1
    for mask in range(1,ones+1):
        L=[u for u in U if (mask>>u)&1]
        affine=all((mask>>(x^y^L[0]))&1 for x in L for y in L)
        assert affine==(mask in dist)
        if affine:assert dist[mask]==d-len(L).bit_length()
    return dict(nonempty=ones,admissible=len(dist)-1,by_distance=dict(Counter(dist[x] for x in dist if x)))
def check():
    detail=read('lift');notes={}
    for name,A,b,L,d,k in extra():
        for arm,r in detail[name].items():
            n=len(b);V=range(n)
            def observe(x,w):
                for a in w:x=A[a][x]
                return b[x]
            raw=[[observe(x,w)^observe(0,w) for w in r['words']] for x in V]
            assert len(set(map(tuple,raw)))==n
            def par(row,u):return sum(row[i] for i in range(len(row)) if u>>i&1)%2
            merged=[(x,y) for x,y in combinations(V,2) if L[x]==L[y]]
            G=[]
            for i,(u,v,h) in enumerate(r['gates']):
                g=[(h>>(2*par(x,u)+par(x,v)))&1 for x in raw]
                if arm=='protect':
                    assert all(g[x]==g[y] for x,y in merged)
                    t=r['failures'][i][0]
                    assert sum(g[x] for x in V if t>>x&1)%2==1
                    assert h.bit_count()%2
                G.append(g)
            if k=='miss':
                assert r['answer'] is None
                diff=[sum((x^y)<<i for i,(x,y) in enumerate(zip(raw[u],raw[v]))) for u,v in merged]
                assert len(merged)==3 and len(set(diff))==1
                points=[sum(x<<i for i,x in enumerate(z)) for z in raw]
                a,c=[points[i]^points[j]^points[l] for i,j,l in zip(*merged)]
                assert L[points.index(a)]!=L[points.index(c)]
                continue
            assert len(merged)==1<<(k-1)
            assert r['answer'] is not None
            M=[tuple(par(raw[x]+[col[x]^col[0] for col in G],w) for w in r['answer']) for x in V]
            assert all((M[x]==M[y])==(L[x]==L[y]) for x,y in combinations(V,2))
            used=sum(any(w>>(d+i)&1 for w in r['answer']) for i in range(len(G)))
            assert used>=d-k
            if arm in ('protect','special'):assert len(G)==d-k
            if '_' in name:
                C=notes.setdefault(arm,Counter());C.update(used=used,used_min=int(used==d-k),added_min=int(len(G)==d-k))
    return dict(summary=notes,tiny=[small(d) for d in (2,3,4)])
if __name__=='__main__':
    start=time.perf_counter_ns();r=check()
    Path('audit_lift.json').write_text(json.dumps(r,sort_keys=True)+'\n')
    print(r,time.perf_counter_ns()-start,'ns')
