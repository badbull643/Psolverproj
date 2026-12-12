from run import e
from local import local
from audit import enum
from bank import *
from time import perf_counter_ns as ns
from statistics import median
def normals(p):
    n=1<<p;M=(1<<n)-1
    C=e.catalogue([2,p,0,range(n)])[0]
    return C,[z|((z^M)<<n) for z in C]
def full(D,pre):
    p,m,Y=D;P,B=pre;n=len(P);V=(1<<n)-1;both=(1<<(2*n))-1
    _,_,A=e.compile_rows([2]+D);Q=[];Z=[0]*m
    def masks(S):
        # Oriented tests returning 1 on all denied rows can safely output i on zero.
        W=[];U=0
        for a in A:
            w=both;g=S&~a
            while g and w:
                l=g&-g;w&=B[l.bit_length()-1];g^=l
            W.append(w);U|=w
        rev=(U>>n)|((U&V)<<n)
        return [w&rev for w in W]
    for q in range(1,n):
        S=V^P[q];L=masks(S)
        if not any(L):continue
        R=masks(P[q])
        if not any(R):continue
        Q.append(q)
        for t,G in ((S,L),(P[q],R)):
            for i,w in enumerate(G):
                if not w:continue
                for x in e.bits(t&~Z[i]):
                    if w&~B[x]:Z[i]|=1<<x
    return [Q,[sum(1<<i for i,v in enumerate(Z) if v>>x&1) for x in range(n)]]
def quarters(p):
    n=1<<p;V=(1<<n)-1;P=normals(p)[0];X=[0]*n;j=0
    for q in range(1,n):
        for h in range(q+1,n):
            if (q^h)<h:continue
            for x in range(n):X[x]|=1<<(j+2*(P[q]>>x&1)+(P[h]>>x&1))
            j+=4
    return X,(1<<j)-1
def fast(D,pre):
    p,m,Y=D;X,V=pre;Z=[0]*len(Y)
    for i in range(m):
        w=V
        for x,y in enumerate(Y):
            if not y>>i&1:w&=~X[x]
            if not w:break
        if w:
            for x,v in enumerate(X):
                if v&w:Z[x]|=1<<i
    return Z
if __name__=='__main__':
    I=read('inputs');R=read('exact');L=read('local');T={};B={}
    arms=['audit','full','flat','joint','index']
    for j in range(3):
        cache={}
        for i,(k,D) in enumerate(I.items()):
            s=(i+2*j)%5
            for a in arms[s:]+arms[:s]:
                p=D[0];g=(a,p);t=ns()
                if a=='index':P=quarters(p)
                elif a=='audit':P=None
                elif a=='full':P=normals(p)
                else:P=e.catalogue([2]+D)[0]
                q=ns()
                # Timed per-case builds are deterministic. When modelling reuse
                # charge first build only, using the same contents thereafter.
                P=cache.setdefault(g,P);h=ns()
                if a=='audit':v=enum(D)
                elif a=='full':v=full(D,P)
                elif a=='index':v=fast(D,P)
                else:v=local(D,a,P)[0]
                u=ns()
                assert v==(R[k] if a in ['audit','full'] else L[k]['flat' if a=='index' else a][0])
                T.setdefault(k+':'+a,[]).append([q-t,u-h])
        print('rotation',j+1,flush=True)
    write('all_times',T)
    for a in arms:
        cold=[];shared=[];base=[]
        for j in range(3):
            t=s=0;seen=set()
            for k,D in I.items():
                prep,solve=T[k+':'+a][j];t+=prep+solve;s+=solve
                if D[0] not in seen:s+=prep;seen.add(D[0])
            cold.append(t);shared.append(s)
        print(a,median(cold)/1e6,median(shared)/1e6)
