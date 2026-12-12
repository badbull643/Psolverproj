# independent subset recurrence, no inherited solver imports
import ast,time,json,resource
from functools import cache
t=time.perf_counter()
p,h,v,w,*G=ast.literal_eval(open('collide.log').readlines()[1][2:])
def audit(g):
 @cache
 def run(X,Y,active,rem,strict):
    A=set(g[x] for x in X)
    if len({h[y]>>i&1 for i in A for y in Y})==1:return 0,['out',h[Y[0]]>>g[X[0]]&1]
    opts=[]
    for i,c in enumerate(w+v):
        inside=i<4
        j=i if inside else i-4
        B=X if inside else Y
        parts=[tuple(x for x in B if (x>>j&1)==a) for a in (0,1)]
        if not all(parts):continue
        rows=len({tuple(h[y]>>i&1 for y in Y) for i in A})
        exitcost=int(not inside and active>0 and rows>1)
        if rem<exitcost or (strict and exitcost and rows>=active):continue
        z=[run(b,Y,active or rows,rem,strict) if inside else run(X,b,0,rem-exitcost,strict) for b in parts]
        opts.append((c+max(a for a,b in z),[i,z[0][1],z[1][1]]))
    return min(opts)
 @cache
 def profile(X):
    A=set(g[x] for x in X)
    if len(A)<2:return [0]*8
    R=[]
    for i,c in enumerate(w):
        parts=[tuple(x for x in X if x>>i&1==b) for b in (0,1)]
        if all(parts):
            L,H=map(profile,parts);R.append([c+max(u,z) for u,z in zip(L,H)])
    flags=[len(A)==3,True,*[i in A for i in range(3)],*[i in A and j in A for i,j in [(0,1),(0,2),(1,2)]]]
    return [min(a) if b else 0 for a,b in zip(zip(*R),flags)]
 X=tuple(range(16));Y=tuple(range(8));assert profile(X)==p
 Z=[run(X,Y,0,k,b) for k,b in [(0,False),(1,False),(3,False),(3,True)]]
 for cost,P in Z:
    worst=0
    for x in X:
        for y in Y:
            T=P;c=0
            while T[0]!='out':
                i,a,b=T;c+=1;T=b if ((x+16*y)>>i)&1 else a
            assert T[1]==h[y]>>g[x]&1;worst=max(worst,c)
    assert worst==cost
 return Z
for d,g in G:
 Z=audit(g);print(d,[z[0] for z in Z]);assert [z[0] for z in Z]==[7,d,d,7]
 json.dump([p,h,v,w,g,Z],open(f'witness{d}.json','w'))
print(time.perf_counter()-t,resource.getrusage(0).ru_maxrss)
