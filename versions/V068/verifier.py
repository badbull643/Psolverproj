"""Does not import the search module. Completeness checked separately."""
from itertools import product
def check(T,result):
    V=range(len(T));maps=[];edges=[set() for i in V]
    def act(code,x):
        if code=='id':return x
        y=int(code[1:])
        return T[x][y] if code[0]=='R' else T[y][x]
    for p,why in result['moves']:
        assert sorted(p)==list(V)
        if isinstance(why,int):
            row=T[why];unit=T.index(tuple(V));u=row.index(unit)
            assert all(T[T[why][x]][u]==p[x] for x in V)
        else:assert all(act(why[0],act(why[1],x))==p[x] for x in V)
        for x in V:
            edges[x].add(p[x])
            for y in V:assert T[p[x]][p[y]]==p[T[x][y]]
        maps.append(tuple(p))
    labels=[None]*len(T)
    for i in V:
        if labels[i] is not None:continue
        todo=[i];labels[i]=i
        while todo:
            for j in edges[todo.pop()]:
                if labels[j] is None:labels[j]=i;todo.append(j)
                assert labels[j]==i
    assert tuple(labels)==result['partition'] and len(set(maps))==len(maps)
    return set(maps)
def full(T):
    V=range(len(T));e=tuple(V)
    gen={a for a in list(T)+list(zip(*T)) if len(set(a))==len(T)}
    dist={e:0};todo=[e];valid=[]
    for p in todo:
        if all(p[T[x][y]]==T[p[x]][p[y]] for x in V for y in V):valid.append(p)
        for f in gen:
            q=tuple(f[x] for x in p)
            if q not in dist:dist[q]=dist[p]+1;todo.append(q)
    return dist,valid
def reference(T):
    n=len(T);V=tuple(range(n));F=[V]+list(T)+list(zip(*T))
    outputs=set()
    for a in F:
        if len(set(a))!=n:continue
        for b in F:
            if len(set(b))==n:outputs.add(tuple(a[i] for i in b))
    return {p for p in outputs if all(tuple(p[u] for u in T[i])==tuple(T[p[i]][j] for j in p) for i in V)}
