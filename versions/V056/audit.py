"""Independent checks. No bit-parallel truth or union routine used for answers."""
from language import *
from collections import Counter
def edges(E):return tuple(map(tuple,E))
def mat(E):
    n=nv(E)
    return [[sum(1<<v for v in range(n) if (i,a,v) in E) for i in range(n)] for a in range(2)]
def accepts(P,G):return check(P,G) is not None
def through_five(L):
    # Grow all numbering orders, no isomorphism pruning during growth.
    levels=[{()}]
    for k in range(5):
        layer=set()
        for G in levels[-1]:
            n=nv(G)
            for v in range(n+1):
                for a in (0,1):
                    for u in range(n):
                        t=(u,a,v)
                        if t not in G:layer.add(tuple(sorted(G+(t,))))
        levels.append(layer)
    print('unpruned by level',list(map(len,levels)),flush=True)
    census=[]
    for h in levels[1:]:
        seen=set()
        for g in sorted(h):
            if g in seen:continue
            census.append(g)
            for p in it.permutations(range(1,nv(g))):
                z=(0,)+p
                seen.add(tuple(sorted((z[i],a,z[j]) for i,a,j in g)))
        assert h<=seen
    # Compare up to isomorphism to the primary enumerator.
    assert sorted(map(canonical,census))==sorted(language(5))
    # Evaluate all rules via a prefix tree of joint bindings. Edge order may need changing.
    trie={}
    for j,q in enumerate(L):
        todo=list(q);d=trie;known={0}
        while todo:
            e=next(t for t in todo if t[0] in known)
            todo.remove(e);known.add(e[2]);d=d.setdefault(e,{})
        d[None]=1<<j
    def evaluate(g):
        rel={}
        for i,a,j in g:rel.setdefault((i,a),[]).append(j)
        val=[0,None,None,None,None]
        def visit(d):
            m=0
            for e,t in d.items():
                if e is None:m|=t;continue
                i,a,j=e;dest=rel.get((val[i],a),())
                if val[j] is None:
                    for v in dest:
                        val[j]=v;m|=visit(t)
                    val[j]=None
                elif val[j] in dest:m|=visit(t)
            return m
        return visit(trie)
    rows=load('five.json');sig={evaluate(g) for g in census}
    assert len(rows)==len(sig) and sig=={x for x,g in rows}
    assert all(evaluate(g)==x for x,g in rows)
    print('independent structures/signatures',len(census),len(sig),flush=True)
    return sig
def bounds(q,L):
    sig=through_five(L)
    C=q['canonical'];U=(1<<len(C))-1
    D=load('bound.json')
    assert L[4]==((0,0,0),(0,1,0)) and C[4]==U
    assert len(set(C))==len(L)
    J=[i for i,x in enumerate(C) if x!=U and not any(x!=y and y!=U and x|y==y for y in C)]
    assert J==D['pivots'] and len(J)==44
    V=sum(1<<i for i in J)
    assert max((m&V).bit_count() for m in C if m!=U)==1
    rows={x&V for x in sig if x!=U}
    # Independent recurrence. At each state force the lowest remaining bit
    # then discard dominated options only after projection.
    @lru_cache(None)
    def cover(s):
        if not s:return 0
        active={s&m for m in rows if m&(s&-s)}
        return 1+min(cover(s^m) for m in active if all(x==m or m&x!=m for x in active))
    assert len(D['five'])==cover(V)==13
    s=V
    for m in D['five']:assert m in rows;s&=~m
    assert s==0
    print('independent cover',len(J),cover(V),cover.cache_info(),flush=True)
def walk(L,T,cap):
    assert len(T)==len(L)-1
    visited=set();p=[]
    maps=[mat(edges(g)) for g,y,n in T]
    for h,P in enumerate(L):
        j=d=e=0
        while j>=0:
            visited.add(j);G,y,n=T[j]
            assert 0<len(G)<=cap and len(set(edges(G)))==len(G)
            j=y if accepts(P,maps[j]) else n
            d+=1;e+=len(G);assert d<len(L)
        assert j==-1-h
        p.append([d,e])
    assert len(visited)==len(T)
    return p
def verify(tag):
    q=load(tag+'.json');L=list(map(edges,q['reps']));n=len(L)
    def signature(g):
        M=mat(edges(g))
        return sum(1<<i for i,P in enumerate(L) if accepts(P,M))
    for p,j in zip(language(q['cap']),q['index'],strict=True):
        assert accepts(p,mat(L[j])) and accepts(L[j],mat(p))
    assert len(set(q['canonical']))==n
    assert list(map(signature,L))==q['canonical']
    assert list(map(signature,q['extra']))==q['extra_scores']
    for i,name in enumerate(['directed','maps','permutation','affine']):
        assert list(map(signature,q['holdouts'][32*i:32*i+32]))==q['holdout_scores'][name]
    E=L+list(map(edges,q['extra']))
    for name,c in q['cases'].items():
        T=[]
        for ids,cost,y,no in c['nodes']:
            g=E[ids[0]]
            if len(ids)>1:
                s=nv(g)-1
                g=tuple(set(g)|{(i and i+s,a,j and j+s) for i,a,j in E[ids[1]]})
            assert cost==len(g)
            T.append((g,y,no))
        assert walk(L,T,2*q['cap'])==c['times']
    print(tag,n,len(q['cases']),'trees validated',flush=True)
    if tag=='main':
        bounds(q,L)
        for f,b,w in [('greedy_five',5,15),('greedy_six',6,11),('upper5',5,14),('optimal_five',5,13),('optimal_six',6,10),('optimal_eight',8,10)]:
            t=walk(L,load(f+'.json'),b);a,c=zip(*t)
            print(f,Counter(a),sum(a),sum(c),max(c),'both loops',t[4])
            assert max(a)==w and (w!=10 or sum(a)==8865)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    t=now()
    for tag in ['dev','main']:verify(tag)
    save('audit_ns.json',now()-t)
