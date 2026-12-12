"""Reachable product of positives, independent table elimination and feasibility."""
from language import *
from collections import deque
def product(M):
    root=(0,)*len(M)
    p=[root];idx={root:0};E=[]
    for i,x in enumerate(p):
        for a in range(2):
            for y in it.product(*(bits(D[a][v]) for D,v in zip(M,x))):
                if y not in idx:idx[y]=len(p);p.append(y)
                E.append((i,a,idx[y]))
    return p,tuple(E)
def sim(E,n,M):
    # Greatest simulation, with no arbitrary bound on unfolding depth.
    R=[(1<<len(M[0]))-1]*n
    while True:
        old=R[:]
        for i,a,j in E:
            R[i]&=sum(1<<k for k,t in enumerate(M[a]) if t&old[j])
        if R==old:return R
def hom(E,n,M):
    D=[(1<<len(M[0]))-1]*n;D[0]=1
    def solve(D):
        again=True
        while again:
            again=False
            for i,a,j in E:
                x=y=0
                for v in bits(D[i]):
                    ok=M[a][v]&D[j]
                    if i==j:ok&=1<<v
                    if ok:x|=1<<v;y|=ok
                if not x:return None
                if D[i]!=x or D[j]!=y:
                    D[i]=x;D[j]=y;again=True
        cand=[k for k,u in enumerate(D) if u.bit_count()>1]
        if not cand:return [z.bit_length()-1 for z in D]
        i=min(cand,key=lambda k:D[k].bit_count())
        for z in bits(D[i]):
            d=D[:];d[i]=1<<z;ans=solve(d)
            if ans is not None:return ans
        return None
    return solve(D)
def eliminate(E,M):
    # Boolean variable elimination. Each edge contributes a relation table.
    scope={u for i,a,j in E for u in (i,j)}
    domains={i:range(len(M[0]) if i else 1) for i in scope}
    factors=[]
    for i,a,j in E:
        s=tuple(sorted({i,j}))
        F={tuple(env[v] for v in s) for x in domains[i] for y in domains[j]
            if (i!=j or x==y) and M[a][x]>>y&1 for env in [{i:x,j:y}]}
        if not F:return False
        factors.append((s,F))
    while scope:
        def neighbours(v):
            return set().union(*(s for s,_ in factors if v in s))-{v}
        z=min(scope,key=lambda v:(len(neighbours(v)),v))
        sub=[(s,F) for s,F in factors if z in s]
        rest=tuple(sorted(neighbours(z)))
        factors=[(s,F) for s,F in factors if z not in s]
        U=set()
        for vals in it.product(*(domains[u] for u in rest)):
            env=dict(zip(rest,vals))
            for w in domains[z]:
                env[z]=w
                if all(tuple(env[v] for v in s) in F for s,F in sub):
                    U.add(vals);break
        if not U:return False
        if rest:factors.append((rest,U))
        scope.remove(z)
    return True
def bounded(E,neg,cap=4):
    # Expand from the root only. A tuple of edge indices represents a subset.
    pool=[()];tried=0;queries=0
    for depth in range(1,cap+1):
        work=set()
        for g in pool:
            reached={0}|{E[t][2] for t in g}
            for i,(u,a,v) in enumerate(E):
                if u in reached and i not in g:work.add(tuple(sorted(g+(i,))))
        pool=sorted(work)
        for g in pool:
            Q=[E[t] for t in g];tried+=1
            for M in neg:
                queries+=1
                if eliminate(Q,M):break
            else:return Q,tried,queries
    return None,tried,queries
def unbounded(M):
    h=len(M)//2;p,E=product(M[:h])
    return dict(states=p,edges=E,hom=[hom(E,len(p),D) for D in M[h:]],
                simulation=[sim(E,len(p),D) for D in M[h:]])
