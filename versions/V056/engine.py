"""V56. Every graph is an edge tuple (from, action number, to). Vertex 0 is the root."""
from language import *
from collections import defaultdict,Counter
def graph(E):
    M=[[0]*nv(E) for _ in range(2)]
    for i,a,j in E:M[a][i]|=1<<j
    return M
def glue(P,Q):
    d=nv(P)-1
    return tuple(sorted(set(P)|{(u+d if u else 0,a,v+d if v else 0) for u,a,v in Q}))
def size(P,Q):
    return len(P)+len(Q)-sum(u==v==0 and (u,a,v) in Q for u,a,v in P)
@lru_cache(None)
def atom_supports(n):
    # Bit k indexes a padded assignment of four free variables on n points.
    S=[[[[0]*n for _ in range(n)] for _ in range(5)] for _ in range(5)]
    for k,tail in enumerate(it.product(range(n),repeat=4)):
        v=(0,)+tail;b=1<<k
        for i,x in enumerate(v):
            for j,y in enumerate(v):S[i][j][x][y]|=b
    return S
def truth(L,E):
    S=atom_supports(nv(E))
    mats=[[],[]]
    for x,a,y in E:mats[a].append((x,y))
    T={}
    for i,j,a in it.product(range(5),range(5),range(2)):
        z=0
        for x,y in mats[a]:z|=S[i][j][x][y]
        T[i,a,j]=z
    mask=0
    for k,Q in enumerate(L):
        z=-1
        for e in Q:
            z&=T[e]
            if not z:break
        if z:mask|=1<<k
    return mask
def transpose(rows,n):
    cols=[0]*n
    for i,row in enumerate(rows):
        for j in bits(row):cols[j]|=1<<i
    return cols
def classes(cap):
    syntax=language(cap)
    full=[truth(syntax,E) for E in syntax]
    seen={};index=[]
    for i,s in enumerate(full):
        # Equal columns imply mutual maps via the two identity assignments.
        j=seen.setdefault(s,len(seen))
        index.append(j)
    reps=list(dict.fromkeys(index))
    lookup=[index.index(j) for j in reps]
    L=[syntax[i] for i in lookup]
    C=[sum(1<<j for j,o in enumerate(lookup) if full[t]>>o&1) for t in lookup]
    assert len(set(C))==len(L) and all(s>>j&1 for j,s in enumerate(C))
    return syntax,index,L,C
def split_pieces(Q):
    # Each edge chooses a side of a root union. A vertex touching both must be the root.
    pairs=set()
    for flags in range(1<<len(Q)):
        A=[e for j,e in enumerate(Q) if flags>>j&1]
        B=[e for j,e in enumerate(Q) if not flags>>j&1]
        vertices=lambda G:{x for u,_,v in G for x in (u,v)}
        shared=(vertices(A)&vertices(B))|{0}
        def part(G):
            p={x:i+1 for i,x in enumerate(sorted(vertices(G)-shared))}
            return canonical(tuple(set((p.get(u,0),a,p.get(v,0)) for u,a,v in G)))
        pairs.add((part(A),part(B)))
    return sorted(pairs)
def compile_glue(syntax,index,L,C):
    meaning=dict(zip(syntax,index));meaning[()]=len(L)
    allmask=(1<<len(L))-1
    rows=transpose(C,len(L))+[allmask]
    splits=[[(rows[meaning[P]],rows[meaning[Q]]) for P,Q in split_pieces(T)] for T in L]
    return splits
def answer_union(splits,i,t):
    # All partners that make hypothesis t true with anchor i.
    m=0
    for a,b in splits[t]:
        if a>>i&1:m|=b
    return m
def random_graph(r,cap):
    k=r.randint(1,2*cap);E=[];n=1
    while len(E)<k:
        t=(r.randrange(n),r.randrange(2),r.randrange(n+1))
        if t in E:continue
        E.append(t);n=max(n,1+t[2])
    return tuple(sorted(E))
def holdouts(cap):
    r=Random(560200+cap);out=[];counts={}
    for f in ['directed','maps','permutation','affine']:
        count=0;block=[]
        while len(block)<32:
            count+=1
            def edges():
                for a in range(2):
                    if f=='directed':
                        for u,v in it.product(range(8),repeat=2):
                            if r.random()<.21:yield (u,a,v)
                    else:
                        if f=='permutation':targets=r.sample(range(8),8)
                        if f=='maps':targets=r.choices(range(8),k=8)
                        if f=='affine':
                            b,x,y,z=[r.randrange(8) for _ in range(4)]
                            targets=[b^(x if u&1 else 0)^(y if u&2 else 0)^(z if u&4 else 0) for u in range(8)]
                        for u,v in enumerate(targets):yield (u,a,v)
            E=tuple(sorted(edges()))
            reach={0}
            for _ in range(7):reach|={v for u,a,v in E if u in reach}
            if len(reach)==8 and len(E)>8 and E not in out and E not in block:block.append(E)
        counts[f]=count;out+=block
    return counts,out
