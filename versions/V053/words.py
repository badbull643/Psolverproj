"""Retrospective comparison with a specialised algorithm on bijections."""
import json
from collections import deque,Counter
from grammar import *
from study import now,write
from controls import raw
def shortest(a,b,maps):
    todo=deque([(a,b,'')]);seen={(a,b)};cost=0
    while todo:
        x,y,w=todo.popleft()
        for c,f in zip('RS',maps):
            u,v=f[x],f[y];cost+=1
            if (u==a)!=(v==b):return w+c,cost
            if (u,v) not in seen:
                seen.add((u,v));todo.append((u,v,w+c))
    return None,cost
def orbit(a,maps):
    labels={a:''};todo=deque([a])
    while todo:
        x=todo.popleft()
        for c,f in zip('RS',maps):
            if f[x] not in labels:
                labels[f[x]]=labels[x]+c;todo.append(f[x])
    return labels
def act(a,w,maps):
    for c in w:a=maps[c=='S'][a]
    return a
def verify(a,b,w,maps):
    if w:
        assert (act(a,w,maps)==a)!=(act(b,w,maps)==b)
    else:
        L=orbit(a,maps)
        P={u:act(b,v,maps) for u,v in L.items()}
        assert len(set(P.values()))==len(L) and P[a]==b
        assert all(P[f[u]]==f[P[u]] for u in L for f in maps)
def process(V):
    maps=[[x.bit_length()-1 for x in A] for A in V[1:]]
    T=now();rec=[]
    for j in ones(raw(V)):
        a,b=pairs[j]
        rec.append([a,b,*shortest(a,b,maps)])
    dt=now()-T
    for a,b,w,n in rec:verify(a,b,w,maps)
    return rec,dt
out=[];total=0
for row in json.load(open('test.json')):
    if row['kind']=='bijection':
        rec,dt=process(row['V']);total+=dt
        assert sum(bool(w) for _,_,w,_ in rec)>=row['possible']
        out.append([row['family'],row['i'],rec])
for f in ['permutation','hom']:
    records=[r for fam,i,rec in out if fam==f for r in rec]
    print(f,len(records),Counter(len(w) if w else None for a,b,w,n in records),sum(n for a,b,w,n in records))
# On the 3-element set both generators follow 2 -> 1 -> 0 -> 0.
# 1 and 2 have identical return words. 1 alone has a predecessor.
m=[[0,0,1]]*2
assert shortest(1,2,m)[0] is None and 1 in m[0] and 2 not in m[0]
write('words.json',out);write('words_ns.json',total)
