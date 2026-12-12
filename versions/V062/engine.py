"""Only inputs to a run are the incidence data and a policy name."""
from math import gcd
from collections import Counter
from time import perf_counter_ns as now
def ids(x):
    while x:
        b=x&-x;yield b.bit_length()-1;x-=b
def parity(S,L,E,C):
    # Each bit is a choice. The extra right hand side is held separately.
    C['tries2']+=1;B={}
    for i in ids(S):
        a=L[i];h=1<<i;b=1;C['xor']+=1
        while a:
            v=a&-a
            if v not in B:B[v]=a,h,b;break
            t,u,w=B[v];a^=t;h^=u;b^=w;C['xor']+=3
        if not a and b:return ['mod',2,[int(h>>j&1) for j in range(len(L))]]
def divide(S,L,E,C,p,depth):
    """Eliminate unit pivots. Divide residual obligations by p when all terms permit it."""
    C['tries'+str(p**depth)]+=1
    I=list(ids(S));J=list(ids(E));k=len(I);m=len(J);width=m+1+k
    H=[[int(L[i]>>j&1) for j in J]+[1]+[int(i==a) for a in I] for i in I]
    C['init']+=k*width;P=p**depth
    for level in range(depth):
        M=P//p**level;R=[];B={}
        # Sweep columns. Once a unit pivot is found, eliminate that column
        # in EVERY other unpivoted equation, including multiples of p.
        for j in range(m):
            if not H:break
            for k,r in enumerate(H):
                C['inspect']+=1
                if r[j]%p:break
            else:continue
            row=H.pop(k);q=pow(row[j],-1,M)
            if q!=1:
                row=[(q*x)%(M if u<=m else P) for u,x in enumerate(row)]
                C['entries']+=width
            for k,r in enumerate(H):
                C['inspect']+=1
                if not r[j]:continue
                q=r[j]
                H[k]=[(x-q*y)%(M if u<=m else P) for u,(x,y) in enumerate(zip(r,row))]
                C['entries']+=width
        for row in H:
            if row[m]%p:
                h=[0]*len(L)
                for a,b in zip(I,row[m+1:]):h[a]=b%(p**(level+1))
                return ['mod',p**(level+1),h]
            if level+1<depth:
                R.append([x//p for x in row[:m+1]]+row[m+1:])
                C['entries']+=width
        H=R
        if not H:break
def components(S,E,A,L,C):
    C['parts']+=1;U=S
    while U:
        x=U&-U;seen=0;T=0;g=0
        while x:
            v=x&-x;x-=v;T|=v
            y=(L[v.bit_length()-1]&E)&~seen;seen|=y;C['flood']+=1
            for j in ids(y):
                g=gcd(g,A[j].bit_count());x|=A[j]&~T;C['flood']+=1
        if not g or T.bit_count()%g:return ['part',T]
        U^=T
class Stop(Exception):pass
def solve(n,A,mode,cap=12000):
    t=now();C=Counter();N=len(A);L=[0]*n
    for j,a in enumerate(A):
        for i in ids(a):L[i]|=1<<j;C['index']+=1
    clash=[]
    for a in A:
        w=0
        for i in ids(a):w|=L[i];C['index']+=1
        clash.append(w)
    U=(1<<n)-1;V=(1<<N)-1;bad={}
    def rec(S,E,limit,phase):
        if not S:return []
        if S in bad:C['hit']+=1;return None
        if C['states']>=limit:raise Stop
        C['states']+=1
        degree=N+1
        for i in ids(S):
            w=E&L[i];d=w.bit_count();C['scan']+=1
            if d<degree:j=i;opt=w;degree=d
            if not degree or mode=='first':break
        if degree>=2:
            h=None
            if mode=='parts':h=components(S,E,A,L,C)
            if mode=='each' or S==U:
                if mode=='parity':h=parity(S,L,E,C)
                if mode in ('lift','both','each') or phase:
                    h=divide(S,L,E,C,2,3)
                if mode in ('three','both','each') or phase:
                    if h is None:h=divide(S,L,E,C,3,1)
            if h is not None:bad[S]=h;return None
        for k in ids(opt):
            C['branch']+=1
            rest=rec(S^A[k],E&~clash[k],limit,phase)
            if rest is not None:return [k]+rest
        bad[S]=['cut',j]
        return None
    try:
        if mode=='wait':
            try:r=rec(U,V,min(cap,64),False)
            except Stop:
                C['restart']+=1;r=rec(U,V,cap,True)
        else:r=rec(U,V,cap,False)
        proof=['yes',r] if r is not None else ['no',bad]
    except Stop:proof=['cap',None]
    C['stored']=len(bad)
    C['search']=sum(C[k] for k in ['index','hit','states','scan','branch','xor','init','inspect','entries','flood'])
    return proof,dict(C),now()-t
