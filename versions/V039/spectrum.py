from math import gcd
from diagram import *
def primitive(v):
 d=gcd(*v)
 return [x//d for x in v] if d>1 else v
def basis(items,log):
    # Keep genuine partial products as witnesses. Reduce copies only.
    piv={};B=[]
    for cost,mask,v in sorted(items,key=lambda r:(-r[0],r[1])):
        log[0]+=1
        if not any(v):continue
        a=primitive(v);u=a
        for i in sorted(piv):
            if u[i]:
                b=piv[i];u=primitive([x*b[i]-y*u[i] for x,y in zip(u,b)])
        if any(u):
            i=next(i for i,x in enumerate(u) if x);piv[i]=u
            B.append((cost,mask,a))
            log[1]=max(log[1],max(abs(x).bit_length() for x in u+a))
    return B
def forward(v,E,n,s):
    u=[0]*n
    for z,(a,b) in zip(v,E):u[a]+=z;u[b]+=s*z
    return u
def backward(v,E,s):return [v[a]+s*v[b] for a,b in E]
def spectrum(D,u,w):
    L,last=D.layers(u);log=[0,0];S=[None]*(len(L)+1);S[-1]=[(0,0,last)]
    for i in range(len(L)-1,-1,-1):
        q,E,n=L[i]
        S[i]=basis([(c+w[q]*b,m|(b<<q),backward(v,E,1-2*b)) for c,m,v in S[i+1] for b in (0,1)],log)
    d,top,_=S[0][0];root=0;ex=[];B=[(0,0,[1])]
    for i,(q,E,n) in enumerate(L):
        A=[(c,m,forward(v,E,n,1)) for c,m,v in B]
        best=(-1,0)
        for c,m,v in A:
            for k,j,z in S[i+1]:
                if c+k<=best[0]:break
                if sum(x*y for x,y in zip(v,z)):
                    best=(c+k,m|j);break
        assert best[0]<=d
        if best[0]<d:root|=1<<q
        ex.append((q,*best))
        B=basis(A+[(c+w[q],m|1<<q,forward(v,E,n,-1)) for c,m,v in B],log)
    return dict(degree=d,witness=top,forced=root,exclude=ex,width=max([1]+[n for q,E,n in L]),vectors=log[0],bits=log[1])
