from bank import *
from collections import Counter
from time import perf_counter_ns as ns
from statistics import median
def generate(p,t,remove):
    r=random.Random(7410000+p*11+t)
    U=[1<<i for i in range(p)]
    def scramble(B):
        for _ in range(6*len(B)):
            i,j=r.sample(range(len(B)),2);B[i]^=B[j]
        r.shuffle(B);return B
    a,c,*X=scramble(U);l,h,z=r.sample([1,2,4],3)
    cells=[]
    def put(m,w):
        R=[(q<<1)|b for q,b in w];R=scramble(R)
        cells.append([m,[[v>>1,v&1] for v in R]])
    put(l,[(a,0),(X[0],0)]);put(h,[(a,0),(X[0],1)]);put(l,[(a,1),(c,0)])
    prefix=[(a,1),(c,1)]
    for x in X:put(l|z,prefix+[(x,0)]);prefix.append((x,1))
    put(h if remove else h|z,prefix);r.shuffle(cells)
    return [p,3,cells]
def flat(p,E):
    # Return an origin and directions for an affine equation system.
    piv={}
    for w,b in E:
        while w:
            i=w.bit_length()-1
            if i not in piv:piv[i]=w,b;break
            y,t=piv[i];w^=y;b^=t
        else:
            if b:return None
    a=0;D=[]
    for i in range(p):
        if i not in piv:D.append(1<<i);continue
        w,b=piv[i];a|=(parity(w,a)^b)<<i
        D=[v|(parity(w,v)<<i) for v in D]
    return a,D
def restrict(F,q,b):
    a,D=F;change=parity(a,q)^b
    for j,v in enumerate(D):
        if parity(q,v):
            return a^(v if change else 0),[y^(v if parity(q,y) else 0) for k,y in enumerate(D) if j!=k]
    return None if change else F
def force(F,b):
    a,D=F
    return [(a,b)]+[(v,0) for v in D]
def enumerate_roots(F):
    a,D=F;yield a
    for i in range(1,1<<len(D)):
        a^=D[(i&-i).bit_length()-1];yield a
def fit(p,cells,q,b,L):
    i,j=L;E=[]
    for m,F in cells:
        if (m>>i)&(m>>j)&1:continue
        G=restrict(F,q,b)
        if G is None:continue
        if not (m>>i&1 or m>>j&1):return
        E.append((G[0]|(1<<p),m>>j&1))
        E.extend((d,0) for d in G[1])
    A=flat(p+1,E)
    if A:
        h=A[0];v=h&((1<<p)-1)
        return [v,j,i] if h>>p else [v,i,j]
def solve(p,n,cells,mode):
    K=Counter();cert=[];pairs=list(combinations(range(n),2))
    def test(u,v,q):
        K['roots']+=1
        h=fit(p,cells,q,0,u)
        if h:
            g=fit(p,cells,q,1,v)
            if g:return [q,h,g]
    if mode=='scan':
        for q in range(1,1<<p):
            K['roots']+=1;L=[]
            for b in range(2):
                for u in pairs:
                    K['fits']+=1;h=fit(p,cells,q,b,u)
                    if h:L.append(h);break
                if len(L)<=b:break
            if len(L)==2:return [q]+L,dict(K),cert
        return None,dict(K),cert
    block=1<<(p-2)
    viable=sum(1<<i for i in range(n) if sum(1<<len(F[1]) for m,F in cells if m>>i&1)>=block)
    cells=[(m&viable,F) for m,F in cells]
    K['eliminated']=n-viable.bit_count()
    for u,v in product(pairs,repeat=2):
        J=sorted(set(u+v));mask=sum(1<<i for i in J);K['palettes']+=1
        if any(not m&mask for m,F in cells):cert.append('uncovered');continue
        # Plans may use a proper subset. Bound forced and possible frequency
        # of every answer within the proposed union, including frequency zero.
        impossible=False
        for i in J:
            lo=sum(1<<len(F[1]) for m,F in cells if m&mask==1<<i)
            hi=sum(1<<len(F[1]) for m,F in cells if m>>i&1)
            if (lo+block-1)//block>hi//block:impossible=True;break
        if impossible:cert.append('mass');continue
        E=[]
        for b,(i,j) in enumerate([u,v]):
            for m,F in cells:
                if not (m>>i&1 or m>>j&1):
                    E.extend(force(F,1-b))
        F=flat(p,E)
        if F is None:cert.append('inconsistent');continue
        cert.append(len(F[1]))
        for q in enumerate_roots(F):
            if not q:continue
            a=test(u,v,q)
            if a:return a,dict(K),cert
    return None,dict(K),cert
def consistent(E):
    B={}
    for x,b in E:
        while x:
            h=x&-x
            if h not in B:B[h]=x,b;break
            a,c=B[h];x^=a;b^=c
        else:
            if b:return False
    return True
def verify(D,a):
    p,n,S=D;q,l,r=a
    for m,E in S:
        for b,(v,i,j) in enumerate([l,r]):
            for y,z in enumerate([i,j]):
                if not m>>z&1:assert not consistent(E+[(q,b),(v,y)])
def audit(D):
    p,n,S=D
    for m,E in S:
        assert consistent(E)
        for i,(w,b) in enumerate(E):assert consistent(E[:i]+E[i+1:]+[(w,1-b)])
    assert all(not consistent(E+G) for (_,E),(_,G) in combinations(S,2))
    assert sum(1<<(p-len(E)) for m,E in S)==1<<p
    forced=set(m for m,E in S if m.bit_count()==1)
    assert len(forced)==2
    i,j=forced
    assert all((bool(m&i)+bool(m&j))==1 for m,E in S)
    assert sum(1<<(p-len(E)) for m,E in S if m&i)%2
    return sum(1<<(p-len(E)) for m,E in S if m.bit_count()>1)
def expand(D):
    p,n,S=D
    return [2,p,n,[next(m for m,E in S if all(parity(x,w)==b for w,b in E)) for x in range(1<<p)]]
def run(D,mode):
    t=ns();p,n,S=D;cells=[(m,flat(p,E)) for m,E in S];s=ns()
    a,K,cert=solve(p,n,cells,mode);u=ns()
    if a:verify(D,a)
    w=ns()
    return dict(plan=a,cost=K,certificate=cert,reads=max((a[0]|h[0]).bit_count() for h in a[1:]) if a else -1),[s-t,u-s,w-u]
if __name__=='__main__':
    from run import once
    t=ns()
    I={f'{p}_{j}_{b}':generate(p,j,b) for p in (4,5,6,7,12,24,48,96) for j in range(3) for b in (0,1)}
    gen=ns()-t;save('regions',I)
    R={};T={};s=ns()
    for k,D in I.items():
        w=audit(D)
        assert w==(1<<(D[0]-2))-int(k[-1])
    check=ns()-s
    for rep in range(3):
        for k,D in I.items():
            modes=['symbolic','scan','hybrid','screen'] if D[0]<=7 else ['symbolic']
            for mode in modes[rep:]+modes[:rep]:
                if mode in ('symbolic','scan'):r,t=run(D,mode)
                else:
                    s=ns();M=expand(D);e=ns();r,t=once(M,mode);t[0]+=e-s
                assert bool(r['plan'])==(k[-1]=='0')
                assert R.setdefault(k+':'+mode,r)==r
                T.setdefault(k+':'+mode,[]).append(t)
    save('compact_results',R);save('compact_times',T)
    print('generation and separate audit ms',gen/1e6,check/1e6)
    for group in [0,4,5,6,7,12,24,48,96]:
        for mode in (['symbolic','scan','screen','hybrid'] if group<=7 else ['symbolic']):
            S=[k+':'+mode for k,D in I.items() if (D[0]==group if group else D[0]<=7)]
            print(group,mode,len(S),sum(R[k]['cost'].get('roots',0) for k in S),sum(max(0,R[k]['reads']) for k in S),[round(median(sum(f(x) for x in rep) for rep in zip(*(T[k] for k in S)))/1e6,3) for f in (sum,lambda v:v[0],lambda v:v[1],lambda v:v[2])])
