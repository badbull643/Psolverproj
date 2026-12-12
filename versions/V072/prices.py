import json,itertools,collections
from pathlib import Path
from time import perf_counter_ns as ns
from control import project
from validate import valid,equation,impossible,outcomes
from solver import Problem,reduce_eq,back,bits
from second import walk
def load(x):return json.loads(Path(x+'.json').read_text())
def price(t,paid=0):
    if len(t)==1:return paid.bit_count()
    return max(price(c,paid|t[0]) for c in t[1:])
def cheap(D,d):
    V,X,F=project(D)
    allq=[0]
    for b in X:allq+=[b^x for x in allq]
    O=list(F)
    def obj(B):return next((w for w in O if not F[w]&B),0)
    C=collections.Counter()
    def single(S,used):
        w=obj(S)
        if w:return used.bit_count(),[w]
        best=len(X)+1;plan=None
        for q,Y in enumerate(allq):
            v=(q|used).bit_count()
            if v>=best:continue
            C['leaf_checks']+=1
            t=obj(S&~Y)
            if t:
                u=obj(S&Y)
                if u:best=v;plan=[q,[t],[u]]
        return best,plan
    b,t=single(V,0)
    if not t and d==2:
        for q,Y in enumerate(allq[1:],1):
            if q.bit_count()>=b:continue
            C['roots']+=1
            a,L=single(V^Y,q)
            if a>=b:continue
            c,H=single(Y,q)
            if max(a,c)<b:b=max(a,c);t=[q,L,H]
    assert t and price(t)==b
    for P,w in walk(t):
        assert w in outcomes(D)
        for loss,E in D[5]:
            if loss&w:assert impossible(E+[(equation(D[3],q),z) for q,z in P])
    return dict(weight=b,plan=t,work=dict(C))
def shortest(B,p,C):
    free=[i for i in range(p) if i not in B];base=back(B)
    if len(free)<=16:
        q=[base]
        for i in free:
            w=back(B,1<<i)^base
            q+=[v^w for v in q]
        C['free_trials']+=len(q)
        return min(q,key=int.bit_count)
    def table(a,b):
        T=[0]
        for i in range(a,b):
            col=sum(((u>>i)&1)<<j for j,(u,v) in enumerate(B.values()))
            T+=[v^col for v in T]
        C['half_trials']+=len(T);M={}
        for i,x in enumerate(T):
            if x not in M or i.bit_count()<M[x].bit_count():M[x]=i<<a
        return M
    c=p//2;L=table(0,c);R=table(c,p)
    y=sum(v<<j for j,(u,v) in enumerate(B.values()))
    return min((q|R[z^y] for z,q in L.items() if z^y in R),key=int.bit_count)
def large(D):
    S=Problem(D);R=S.basis();O=outcomes(D);best=None
    for w in O:
        if all(not w&~A for h,x,A in R):best=[0,w,w];break
    else:
        for l,r in itertools.permutations(O,2):
            B=reduce_eq(((x,1-j) for h,x,A in R for j,w in enumerate([l,r]) if w&~A),S.C)
            if B is not None:
                a=shortest(B,S.p,S.C)
                if best is None or a.bit_count()<best[0].bit_count():best=[a,l,r]
    valid(D,'xor',best)
    return dict(weight=best[0].bit_count() if best else -1,plan=best,work=dict(S.C))
def main():
    G=load('inputs');Z=load('depth2');A=load('audit')[0];R=load('records')
    out={};times={}
    for k,D in G.items():
        if D[2]==64:
            start=ns();r=large(D);times[k]=ns()-start
            w=R[k+':point']['result'];r['initial']=w[0].bit_count() if w else -1
            assert bool(w)==bool(r['plan'])
        else:
            if A[k]['two']<0:continue
            start=ns();r=cheap(D,A[k]['two']);times[k]=ns()-start
            r['initial']=price(Z[k+':basis']['plan']);r['primitive']=A[k]['d']
            assert r['initial']>=r['weight']>=r['primitive']
        out[k]=r
    for gr in [False,True]:
        K=[k for k in out if (G[k][2]==64)==gr]
        print(gr,len(K),sum(times[k] for k in K)/1e6,collections.Counter((out[k]['initial'],out[k]['weight']) for k in K))
        print('changed',[(k,out[k]['initial'],out[k]['weight']) for k in K if out[k]['initial']!=out[k]['weight']])
        print('totals',*[sum(out[k].get(a,0) for k in K if out[k]['weight']>=0) for a in ('primitive','initial','weight')])
    for n,o in [('prices',out),('prices_time',times)]:Path(n+'.json').write_text(json.dumps(o,sort_keys=True)+'\n')
if __name__=='__main__':main()
