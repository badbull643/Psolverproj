from bank import *
from itertools import permutations
from collections import Counter
from time import perf_counter
def quotients(p):
    # Unique reduced row echelon basis for each three-dimensional normal space.
    for piv in combinations(range(p),3):
        free=[(i,j) for i,a in enumerate(piv) for j in range(a+1,p) if j not in piv]
        for v in range(1<<len(free)):
            B=[1<<i for i in piv]
            for k,(i,j) in enumerate(free):
                if v>>k&1:B[i]|=1<<j
            yield B
def checkpartition(p,Y):
    # Independent small reference. All affine quarters as masks.
    P=[sum(dot(x,q)<<x for x in range(1<<p)) for q in range(1<<p)]
    V=(1<<(1<<p))-1
    L=set(a&b for q,v in combinations(P[1:],2) for a in (q,V^q) for b in (v,V^v))
    F=[sum(1<<x for x,y in enumerate(Y) if not y>>i&1) for i in range(4)]
    opts={z:[i for i,w in enumerate(F) if not z&w] for z in L}
    slots=[[z for z in L if opts[z] and z>>x&1] for x in range(1<<p)]
    W=[0]*4
    def dfs(S,L):
        if not S:
            for z in L:
                for i in opts[z]:W[i]|=z
            return
        for z in slots[(S&-S).bit_length()-1]:
            if z&S==z:dfs(S^z,L+[z])
    dfs(V,[])
    return [sum(1<<i for i,w in enumerate(W) if w>>x&1) for x in range(len(Y))]
def augment(p,Bad,I,E,F):
    V=(1<<(1<<p))-1
    P=[sum(dot(x,q)<<x for x in range(1<<p)) for q in range(1<<p)]
    pairs=list(combinations(range(8),2));edges={e:i for i,e in enumerate(pairs)}
    match=[[edges[tuple(e)] for e in L] for L in Bad]
    O={k:list(E[k][1]) for k in I};hits=Counter();cost=Counter()
    D={}
    for k,(w,m,Y) in I.items():
        if m<4 or F[k+':hall'][0]==O[k] or not any(all(c) for c,_ in F[k+':hall'][1]):continue
        D[k]=[sum(1<<x for x,y in enumerate(Y) if not y>>i&1) for i in range(m)]
    cost['active']=len(D)
    for B in quotients(p):
        cost['quotients']+=1
        fibers=[V]
        for q in B:fibers=[S&~P[q] for S in fibers]+[S&P[q] for S in fibers]
        for k,Z in D.items():
            # Every one of four distinct labels must be usable on two fibers.
            avail=[0]*8
            for i,deny in enumerate(Z):
                n=0
                for j,v in enumerate(fibers):
                    if not v&deny:avail[j]|=1<<i;n+=1
                if n<2:break
            else:
                if not all(avail):continue
                cost['survive']+=1
                A=[avail[x]&avail[y] for x,y in pairs]
                for L in match:
                    if not all(A[j] for j in L):continue
                    hits[k]+=1
                    for j in L:
                        a,b=pairs[j];S=fibers[a]|fibers[b]
                        while S:
                            z=S&-S;O[k][z.bit_length()-1]|=A[j];S-=z
    for k,X in O.items():
        assert all(x&y==x for x,y in zip(X,F[k+':hall'][0]))
        if p==4:assert checkpartition(p,I[k][2])==X,k
    return O,hits,cost
if __name__=='__main__':
    t=perf_counter();I=read('inputs');E=read('exact');F=read('support')
    B=[L for L,Q in read('partitions').values() if not Q];assert len(B)==56
    Z={};hits={}
    for p in range(4,8):
        X,H,C=augment(p,B,{k:v for k,v in I.items() if v[0]==p},E,F)
        assert C['quotients']==((2**p-1)*(2**p-2)*(2**p-4))//168
        print(p,C,perf_counter()-t,flush=True);Z.update(X);hits.update(H)
    write('shape',Z);write('shape_hits',hits)
    print('relaxation',Counter((bool(F[k+':hall'][1]),any(Z[k]),bool(E[k][0])) for k in I))
    print('strict ordinary rows',[(k,sum(a!=b for a,b in zip(Z[k],E[k][1]))) for k in I if E[k][0] and Z[k]!=E[k][1]])
    print('forced',sum(w.bit_count()>1 and z.bit_count()==1 for k,(p,m,Y) in I.items() if E[k][0] for w,z in zip(Y,Z[k])))
