from run import e,one
from bank import *
from inference import propagate
from collections import Counter
from time import perf_counter_ns as ns
from statistics import median
def cover(D,P,stats):
    p,m,Y=D;N=len(Y);V=(1<<N)-1;M=e.compile_rows([2]+D)
    Z=[0]*N
    for j,A in enumerate(M[-1]):
        if A.bit_count()<N//4:continue
        U=0
        # Every two-dimensional binary space has a unique pair of smallest
        # nonzero normal masks q < r with r < q XOR r.
        for q in range(1,N):
            a=P[q];b=V^a;F=V^A;L=a&F;R=b&F
            for r in range(q+1,N):
                if q^r<r:continue
                stats['planes']+=1
                v=P[r]
                if not L&v:U|=a&v
                if not L&~v:U|=a&~v
                if not R&v:U|=b&v
                if not R&~v:U|=b&~v
                if U==A:break
            if U==A:break
        for x in e.bits(U):Z[x]|=1<<j
    return Z
def spans(D,P):
    # Independent dual algorithm. Use affine hulls of denied points on each side.
    p,m,Y=D;N=len(Y);Z=[0]*N
    for i in range(m):
        for q in range(1,N):
            for b in range(2):
                X=[x for x in range(N) if dot(q,x)==b and not Z[x]>>i&1]
                B={}
                for x in X:
                    if Y[x]>>i&1:continue
                    v=N+x
                    while v:
                        h=v&-v
                        if h not in B:B[h]=v;break
                        v^=B[h]
                for x in X:
                    v=N+x
                    while v and v&-v in B:v^=B[v&-v]
                    if v:Z[x]|=1<<i
    return Z
def local(D,mode,P):
    p,m,Y=D;K=Counter()
    while True:
        K['iterations']+=1
        Z=cover([p,m,Y],P,K)
        if mode=='flat' or not all(Z):return Z,K
        W,h,c=propagate([p,m,Z],'hall');K.update(c)
        if not all(W) or W==Y:return W,K
        Y=W
def timing(D,mode):
    t=ns();p,m,Y=D;A=[2]+D;M=e.compile_rows(A);P,U=e.catalogue(A);K=Counter()
    short=e.scan(M[1],M[2],P,range(len(P)),K)
    if short:a=[0,short,short]
    else:
        Z,F=local(D,mode,P)
        if not all(Z):a=None
        else:
            B=[2,p,m,Z];a=e.branch(B,e.compile_rows(B),P,U,'screen')['plan']
    if a:
        q,l,r=a
        for x,y in enumerate(Y):
            h,i,j=(l,r)[P[q]>>x&1];assert y>>((i,j)[P[h]>>x&1])&1
    return bool(a),ns()-t
if __name__=='__main__':
    I=read('inputs');E=read('exact');F=read('support');Z={};T={};t0=ns()
    for k,D in I.items():
        P,U=e.catalogue([2]+D);Z[k]={}
        for a in ('flat','joint'):
            W,K=local(D,a,P);Z[k][a]=[W,dict(K)]
            if a=='flat':assert W==spans(D,P)
            assert all(x&y==x for x,y in zip(E[k][1],W))
    print('audit ms',(ns()-t0)/1e6,flush=True)
    for rep in range(3):
        for i,(k,D) in enumerate(I.items()):
            A=['screen','flat','joint'];s=(i+rep)%3
            for a in A[s:]+A[:s]:
                if a=='screen':v,d=one(D,a);ok=bool(v['plan']);t=sum(d)
                else:ok,t=timing(D,a)
                assert ok==bool(E[k][0]);T.setdefault(k+':'+a,[]).append(t)
    for g in ('all','design','mixed','solved'):
        S=[k for k in I if g=='all' or k.startswith(g) or g=='solved' and E[k][0]]
        for a in ['screen','flat','joint']:
            ms=median(sum(z) for z in zip(*(T[k+':'+a] for k in S)))/1e6
            print(g,a,round(ms,3),end=' ')
            if a=='screen':print();continue
            anyforced=nfix=nrej=new=miss=0
            for k in S:
                W=Z[k][a][0]
                if not all(W):nrej+=1
                if E[k][0]:
                    B=F[k+':hall'][0];Y=I[k][2]
                    f=sum(w.bit_count()==1 and y.bit_count()>1 for w,y in zip(W,Y))
                    anyforced+=int(f>0);nfix+=f
                    new+=sum(w.bit_count()==1 and b.bit_count()>1 for w,b in zip(W,B))
                    miss+=sum(w.bit_count()>1 and b.bit_count()==1 for w,b in zip(W,B))
            print('rejected',nrej,'fixed',nfix,'in',anyforced,'beyond Hall',new,'miss Hall',miss)
    write('local',Z);write('local_times',T)
