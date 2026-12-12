from menu import *
# Antichain of maps from one-visit types to maximum costs in the preceding visit.
ids={};types=[]
def index(S):
 if S not in ids:ids[S]=len(types);types.append(S)
 return ids[S]
def dominates(a,b):return all(b.get(t,-1)>=v for t,v in a.items())
@cache
def compile2(g,w):
    allmaps={((index(sig(g,w)),0),)}
    for c,a,b,u in moves(g,w):
        for L in compile2(a,u):
            for H in compile2(b,u):
                z=dict(L)
                for i,r in H:z[i]=max(z.get(i,-1),r)
                allmaps.add(tuple(sorted((i,c+r) for i,r in z.items())))
    kept=[]
    for z in sorted(allmaps,key=lambda x:(len(x),sum(y for i,y in x))):
        Z=dict(z)
        if not any(dominates(y,Z) for y in kept):kept.append(Z)
    return tuple(tuple(y.items()) for y in kept)
@cache
def value(M,h,v):
    stop=min(max(c+last(types[i],h,v) for i,c in row) for row in M)
    return min([stop]+[c+max(value(M,a,u),value(M,b,u)) for c,a,b,u in moves(h,v)])
t=time.perf_counter();MS=[]
for d in [6,7]:
 p,h,v,w,g,Z=json.load(open('witness%d.json'%d))
 M=compile2(bytes(g),tuple(w));MS.append(M);a=time.perf_counter()
 print(d,len(types),len(M),a-t,resource.getrusage(0).ru_maxrss,flush=True)
 for H in [bytes([1,3]),bytes(h)]:
    V=(1,)*(len(H).bit_length()-1);r=value(M,H,V)
    assert r==d-3+len(V)
    print(list(H),r,flush=True)
json.dump([types,MS],open('compiled.json','w'))
print(time.perf_counter()-t,resource.getrusage(0).ru_maxrss)
