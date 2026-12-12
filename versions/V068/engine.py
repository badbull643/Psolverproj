"""Generic solver. Table only, square index range below 255. h follows f."""
from collections import Counter,defaultdict
def inverse(f):
    z=[0]*len(f)
    for i,x in enumerate(f):z[x]=i
    return tuple(z)
def comp(h,f):
    return tuple(h[x] for x in f)
def atoms(T,C):
    n=len(T);e=tuple(range(n))
    names={e:'id'}
    for side,A in [('L',T),('R',zip(*T))]:
        for i,f in enumerate(A):
            C['atom_entries']+=n
            if len(set(f))==n:names.setdefault(f,side+str(i))
    C['atoms']=len(names)
    return names
def retain(S,h,f,C):
    C['full_maps']+=1
    S.setdefault(comp(h,f),(h,f))
def direct(T,C,A,lazy):
    n=len(T);V=range(n);S={};cache=set();cells=0
    for f in A:
        for h in A:
            if not lazy:
                z=comp(h,f);C['full_maps']+=1
                if z in cache:continue
                cache.add(z)
            ok=True
            for x in V:
                for y in V:
                    cells+=1
                    if lazy:bad=h[f[T[x][y]]]!=T[h[f[x]]][h[f[y]]]
                    else:bad=z[T[x][y]]!=T[z[x]][z[y]]
                    if bad:ok=False;break
                if not ok:break
            if ok:
                if lazy:retain(S,h,f,C)
                else:S.setdefault(z,(h,f))
    C.update(cell_reads=2*cells,equalities=cells,cached_entries=len(cache)*n)
    return S
def meet(T,C,A):
    n=len(T);F=defaultdict(list);S={}
    P=dict.fromkeys(list(A)+[inverse(h) for h in A])
    for f in P:
        u=inverse(f)
        P[f]=bytes(f[T[x][y]] for x in u for y in u)
    for f in A:F[P[f]].append(f)
    for h in A:
        for f in F.get(P[inverse(h)],()):retain(S,h,f,C)
    C.update(cell_reads=len(P)*n*n,cached_entries=len(P)*n*n,inverse_maps=2*len(A)+len(P),key_bytes=2*len(A)*n*n)
    return S
def guided(T,C,A,log):
    n=len(T);nn=n*n;S={}
    F=list(A);right={inverse(h):h for h in A}
    P=list(dict.fromkeys(F+list(right)))
    ids={f:i for i,f in enumerate(P)}
    back=[inverse(f) for f in P]
    data=[bytearray([255])*nn for f in P]
    C.update(inverse_maps=len(A)+len(P),cached_entries=len(P)*nn)
    pending=[([ids[f] for f in F],[ids[h] for h in right])]
    reads=checks=touch=0
    while pending:
        L,R=pending.pop()
        if not L or not R:continue
        base=L[0];b=data[base];q=back[base];p=P[base];w=-1
        for j in dict.fromkeys(L+R):
            if j==base:continue
            a=data[j];u=back[j];f=P[j]
            for k in range(nn):
                if b[k]==255:
                    b[k]=p[T[q[k//n]][q[k%n]]];reads+=1
                if a[k]==255:
                    a[k]=f[T[u[k//n]][u[k%n]]];reads+=1
                checks+=1
                if b[k]!=a[k]:w=k;break
            if w>=0:break
        if w<0:
            for i in L:
                for j in R:retain(S,right[P[j]],P[i],C)
            continue
        buckets=defaultdict(lambda:([],[]));x,y=divmod(w,n)
        for side,block in enumerate((L,R)):
            for i in block:
                touch+=1
                if data[i][w]==255:
                    u=back[i];data[i][w]=P[i][T[u[x]][u[y]]];reads+=1
                buckets[data[i][w]][side].append(i)
        saved=len(L)*len(R)-sum(len(l)*len(r) for l,r in buckets.values())
        log.append([x,y,len(L),len(R),saved])
        pending.extend(buckets.values())
    C.update(cell_reads=reads,equalities=checks,key_bytes=touch,pivots=len(log))
    assert sum(r[-1] for r in log)+C['full_maps']==len(A)**2
    return S
def specialist(T,C):
    n=len(T);e=tuple(range(n));i=T.index(e);S={};scans=0
    for a,row in enumerate(T):
        if i not in row:scans+=n;continue
        b=row.index(i);scans+=2*(b+1)
        z=tuple(T[u][b] for u in row)
        S.setdefault(z,a)
        C['full_maps']+=1
    C.update(cell_reads=scans+n*C['full_maps']+n*(i+1))
    return S
def partition(S,n):
    parent=list(range(n))
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]];x=parent[x]
        return x
    for f in S:
        for x,y in enumerate(f):
            a,b=find(x),find(y);parent[max(a,b)]=min(a,b)
    return tuple(map(find,range(n)))
def solve(T,mode):
    C=Counter();trace=[];n=len(T)
    if mode=='specialist':
        S=specialist(T,C);maps=[(list(z),a) for z,a in S.items()]
    else:
        A=atoms(T,C)
        if mode=='guided':S=guided(T,C,A,trace)
        elif mode=='meet':S=meet(T,C,A)
        else:S=direct(T,C,A,mode=='lazy')
        maps=[(list(z),[A[h],A[f]]) for z,(h,f) in S.items()]
    C.update(output_entries=n*len(S),map_entries=n*C['full_maps'])
    return dict(cost=dict(C),moves=maps,partition=partition(S,n),trace=trace)
