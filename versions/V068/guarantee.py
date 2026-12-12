"""Post hoc test of a sufficient certificate. All 24 anchors, both relabellings."""
from tables import data
from itertools import product
from collections import Counter
from time import perf_counter_ns as clock
from pathlib import Path
import json
def grow(T,start,arrows):
    pending=list(dict.fromkeys(start));seen=set(pending);reads=0
    for z in pending:
        for a in arrows:
            v=T[z][a];reads+=1
            if v not in seen:seen.add(v);pending.append(v)
    return seen,reads
def binds(T,a,m):
    seen={a};orbit=[a]
    for b in orbit:
        c=m[b]
        if c not in seen:orbit.append(c);seen.add(c)
    L,tests=grow(T,orbit,orbit)
    return len(L),tests,len(orbit)
def first_sufficient(T,a):
    V=tuple(range(len(T)));A=list(dict.fromkeys([V]+list(T)+list(zip(*T))))
    assert all(len(set(w))==len(V) for w in A)
    C=Counter(atoms=len(A),atom_entries=2*len(V)**2)
    seen=set()
    for p in A:
        for q in A:
            C['maps']+=1;f=tuple(q[i] for i in p)
            if f in seen:continue
            seen.add(f);C['image_tests']+=1
            if f[a]==a:continue
            ok=True
            for x in V:
                for y in V:
                    C['cell_tests']+=1
                    if T[f[x]][f[y]]!=f[T[x][y]]:ok=False;break
                if not ok:break
            if ok:
                C['symmetries']+=1
                order,work,size=binds(T,a,f)
                C.update(closure_reads=work,orbit_steps=size)
                if order==len(V):return f,dict(C)
    return None,dict(C)
def direct(T,a):
    V=tuple(range(len(T)));e=T.index(V);tests=0
    for u in V:
        G,c=grow(T,[a,u],[a,u]);tests+=c
        if len(G)==len(T):
            i=T[u].index(e)
            return tuple(T[T[u][x]][i] for x in V),tests
    return None,tests
def main():
    t=clock();coverage=Counter();out=[];tm=Counter()
    for kind,name,rep,T,p in data():
        if name!='A5':break
        V=tuple(range(len(T)));e=T.index(V)
        I=[row.index(e) for row in T]
        inner=[tuple(T[T[u][x]][I[u]] for x in V) for u in V]
        for a in V:
            if a==e:continue
            b=e
            for _ in range(5):b=T[b][a]
            if b!=e:continue
            c=[u for u in V if inner[u][a]==a]
            for u,g in enumerate(inner):
                size,work,steps=binds(T,a,g)
                G,_=grow(T,c+[u],c+[u])
                coverage[rep,len(G),size]+=1
            for method in ['context','direct']:
                t0=clock()
                if method=='context':m,counts=first_sufficient(T,a)
                else:m,r=direct(T,a);counts=dict(closure_reads=r)
                t1=clock()
                assert m is not None and sorted(m)==list(V)
                assert all(T[m[i]][m[j]]==m[T[i][j]] for i in V for j in V)
                # Independent closure under the table and one arrow, without conjugation.
                B={a}
                while True:
                    W=B|{m[i] for i in B}|{T[i][j] for i in B for j in B}
                    if W==B:break
                    B=W
                assert len(B)==len(T)
                tm[method+'_ns']+=t1-t0;tm[method+'_verify_ns']+=clock()-t1
                out.append(dict(rep=rep,anchor=a,arm=method,certificate=m,counts=counts))
    assert len(out)==96
    Path('guarantee.json').write_text(json.dumps(dict(coverage=sorted([list(k)+[v] for k,v in coverage.items()]),out=out),sort_keys=True)+'\n')
    print('all anchors',coverage)
    for k in ['context','direct']:
        records=[r['counts'] for r in out if r['arm']==k]
        print(k,len(records),sum((Counter(r) for r in records),Counter()),'max cells',max(r.get('cell_tests',0) for r in records))
    print('timings',tm,'total ns',clock()-t)
if __name__=='__main__':main()
