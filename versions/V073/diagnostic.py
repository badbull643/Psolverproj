from audit import *
from model import ones
from collections import defaultdict
from time import perf_counter_ns as ns
def diag(D,record):
    t0=ns()
    p,V,C,A=compile_task(D);N=1<<p;X=range(N)
    P=[sum(dot(x,a)<<x for x in X) for a in X];L=P+[w^V for w in P]
    E=[expand(x,p) for x in X];Deny=[V^m for m in A]
    def basis(rows):
        return [sum(1<<x for x in independent((x,rows[x]) for x in ones(m))) for m in Deny]
    def size(B):return sum(z.bit_count() for z in B)
    t1=ns();B=basis([x|N for x in X]);t2=ns();Q=basis(E);t3=ns()
    assert all(not (b&~q) for b,q in zip(B,Q))
    def false_pass():
        for i,j in combinations(range(len(A)),2):
            if B[i]&B[j]:continue
            F=B[i]|B[j];Y=B[i];D=defaultdict(list)
            for c,v in enumerate(L):D[v&F].append(c)
            for u,v in combinations(range(1,N),2):
                g=P[u]&P[v]
                for c in D.get(Y^(g&F),()):
                    a=g^L[c];miss=(Deny[i]&~a)|(Deny[j]&a)
                    if miss:
                        assert not ((B[i]&~a)|(B[j]&a))
                        assert (Q[i]&~a)|(Q[j]&a)
                        return [i,j,c,u,v,next(ones(miss))]
    result=dict(full=size(Deny),affine=size(B),quadratic=size(Q),false_pass=false_pass())
    t4=ns()
    def gate():
        best=(p+1,)
        for i,j in combinations(range(len(A)),2):
            if A[i]|A[j]!=V:continue
            F=A[i]^A[j];Y=Deny[i];D=defaultdict(list)
            for c,w in enumerate(L):D[w&F].append(c)
            for u,v in combinations(range(1,N),2):
                for c in D.get(Y^(P[u]&P[v]&F),()):
                    best=min(best,(((c&(N-1))|u|v).bit_count(),i,j,c,u,v))
        return best
    def treeprice(allowed):
        best=(p+1,)
        for u in range(1,N):
            costs=[]
            for s in (V^P[u],P[u]):
                c=(p+1,)
                for v in X:
                    score=(v|u).bit_count()
                    if score>=c[0]:continue
                    left=next((i for i in allowed if not s&~P[v]&Deny[i]),None)
                    right=next((i for i in allowed if not s&P[v]&Deny[i]),None)
                    if left is not None and right is not None:c=(score,v,left,right)
                costs.append(c)
            best=min(best,(max(c[0] for c in costs),u,costs))
        return best
    if record['category']=='one':
        g=gate();paired=min(treeprice(a) for a in combinations(range(len(A)),2) if A[a[0]]|A[a[1]]==V)
        assert 2<=paired[0]<=g[0]<=min(2*paired[0]-1,p)
        result.update(gate=g,pairtree=paired)
    if record['tree'] and record['category'] not in ('affine','constant'):
        free=treeprice(range(len(A)))
        assert 2<=free[0]<=result.get('pairtree',[p])[0]
        result.update(tree=free)
    return result,[t1-t0,t2-t1,t3-t2,t4-t3,ns()-t4]
if __name__=='__main__':
    K=load('audit');S={};T={}
    for k,D in load('inputs').items():S[k],T[k]=diag(D,K[k])
    save('diagnostic',S);save('diagnostic_times',T)
