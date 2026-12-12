from engine import *
import resource,json,platform
def independent(f,w):
    @cache
    def cost(X):
        if len({f[x] for x in X})==1:return 0
        choices=[]
        for j,c in enumerate(w):
            a=tuple(x for x in X if x>>j&1)
            if a and len(a)<len(X):
                b=tuple(x for x in X if not x>>j&1)
                choices.append(c+max(cost(a),cost(b)))
        return min(choices)
    return cost(tuple(range(len(f))))
def check(F,w,r):
    counts=Counter()
    def visit(p,X,U):
        if p[0]=='out':
            assert all(F[x]==p[1] for x in X);return 0
        typ,V,T,*kids=p
        assert len(set(V))==len(V) and not U.intersection(V)
        def code(x):return T[sum(((x>>i)&1)<<j for j,i in enumerate(V))]
        if typ=='read':
            assert all(F[x]==code(x) for x in X);return sum(w[j] for j in V)
        if len(V)>1:
            counts['blocks']+=1
            if any(a!=i.bit_count()%2 for i,a in enumerate(T)):counts['other']+=1
        a=independent(T,tuple(w[i] for i in V))
        return a+max(visit(k,[x for x in X if code(x)==b],U.union(V)) for b,k in enumerate(kids))
    assert visit(r[1],list(range(len(F))),set())==r[0]
    return counts
if __name__=='__main__':
 t=perf_counter();tables=json.load(open('tables.json'));print(platform.python_version(),platform.machine(),perf_counter()-t)
 with open('results.jsonl','w') as out:
    for s,L in tables.items():
        F=bytes(L);f,V=prune(F,tuple(range(7)));root=block(f,len(V),Counter())
        for w in [(1,)*7,(1,2,3,4,1,2,3)]:
            R=[solve(F,w,m) for m in ['raw','once','dyn']]
            assert len({r[0] for r in R})==1
            a=perf_counter();C=[check(F,w,r) for r in R];dt=perf_counter()-a
            a=perf_counter();d,p=fixed(F,w,R[0][0]);ft=perf_counter()-a
            assert d>=R[0][0]
            print(json.dumps([s,w,bool(root),R,C,dt,d,p,ft]),file=out,flush=True)
        if int(s[-1])==0:print(s,perf_counter()-t,flush=True)
 print(perf_counter()-t,resource.getrusage(0).ru_maxrss)
