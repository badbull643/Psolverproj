from functools import reduce
from operator import and_
from second import *
from functools import lru_cache
import random
def truth(C):
    n,ops,r,w=C;N=1<<n;M=(1<<N)-1
    H=[sum(1<<x for x in range(N) if x>>j&1) for j in range(n)]
    for k,x,*Y in ops:
        a=H[x];b=H[Y[0]] if Y else M
        H.append(a&b if k=='&' else a|b if k=='|' else a^b)
    return H[r]
def full(C):
    n,ops,r,w=C;f=truth(C);N=1<<n
    z=[1-2*((f>>x)&1) for x in range(N)]
    for i in range(n):
        q=1<<i
        for j in range(N):
            if not j&q:z[j],z[j+q]=z[j]+z[j+q],z[j]-z[j+q]
    V={m:sum(w[i] for i in bits(m)) for m,a in enumerate(z) if a}
    return V,f
def check(C,r,V):
    c=r['cert'];d=max(V.values())
    assert c['degree']==d==V[c['witness']]
    assert c['forced']==reduce(and_,(m for m in V if V[m]==d))
    assert r['support']==reduce(int.__or__,V)
    for i,k,j in c['exclude']:
        assert k==max((v for x,v in V.items() if not x>>i&1),default=-1)
        if k>=0:assert V[j]==k and not j>>i&1
def coef(D,u,mask):
    # Signed count via diagram recursion. A skipped selected coordinate cancels exactly.
    @lru_cache(None)
    def rec(x):
        p,l,h=D.nodes[x]
        if x<2:return 1-2*x
        def edge(y):
            k=D.nodes[y][0]
            return 0 if any(mask>>j&1 for j in D.order[p+1:k]) else rec(y)<<(k-p-1)
        return edge(l)+(-1 if mask>>D.order[p]&1 else 1)*edge(h)
    i=D.nodes[u][0]
    return (rec(u)<<i) if not any(mask>>j&1 for j in D.order[:i]) else 0
from corrected import solve
from time import perf_counter
from functools import cache
import sys
sys.setrecursionlimit(10000)
def decide(C):
 n,_,_,w=C
 D=BDD(grouped(C));u=D.compile(C);stats=Counter()
 def cost(m):return sum(w[i] for i in bits(m))
 @cache
 def search(x,b):
    stats['states']+=1;S=D.support(x)
    if cost(S)<=b:return ['leaf',S,x]
    z=spectrum(D,x,w);stats['vectors']+=z['vectors']
    if z['degree']>b:return None
    G=Counter();E={i:k for i,k,_ in z['exclude']}
    for i in bits(S):
        if b==z['degree'] and not z['forced']>>i&1:continue
        stats['derivatives']+=1
        G[D.apply('^',D.restrict(x,{i:0}),D.restrict(x,{i:1}))]|=1<<i
    A=[]
    for m in G.values():
        j=next(bits(m));k=cost(m)
        if k>b or (E[j]>=0 and E[j]+k>b):continue
        v=dict.fromkeys(bits(m),0);a=D.restrict(x,v);v[j]=1;c=D.restrict(x,v)
        A.append((k+max(cost(D.support(a)),cost(D.support(c))),m,a,c))
    for _,m,a,c in sorted(A):
        stats['tries']+=1
        p=search(a,b-cost(m))
        if p:
            q=search(c,b-cost(m))
            if q:return ['test',m,p,q]
        stats['backtracks']+=1
    return None
 z=spectrum(D,u,w);b=z['degree'];p=search(u,b)
 if p:assert verify(D,p)[0]==u
 return [b,p,stats,len(D.nodes)-2]
def rawmin(C):
 n,ops,r,w=C;F=truth(C);Q=[sum(1<<x for x in range(1<<n) if x>>j&1) for j in range(n)]
 @cache
 def rec(s):
    if not s&F or s&F==s:return 0
    return min(w[i]+max(rec(s&q),rec(s&~q)) for i,q in enumerate(Q) if s&q and s&~q)
 v=rec((1<<(1<<n))-1);k=rec.cache_info().currsize;rec.cache_clear();return v,k
t=now();R={s:r for s,dt,r in map(json.loads,open('final.jsonl'))};A={};K=Counter()
for s,C in json.load(open('cases.json')).items():
 r=R[s]['filter'];z=r['cert'];w=C[-1];D=BDD(grouped(C));u=D.compile(C)
 assert coef(D,u,z['witness']) and sum(w[i] for i in bits(z['witness']))==z['degree']
 small=C[0]<=10
 if small:
    V,F=full(C);check(C,dict(cert=z,support=D.support(u)),V)
 a=now();L=[solve(C,f(C),'bdd') for f in (grouped,dfs,sorted_dfs,order,lambda C:list(range(C[0])))]
 dt=now()-a;best=min(x.get('cost',10**6) for x in L)
 a=now()
 try:Y=decide(C)
 except Limit as e:Y=str(e)
 dt2=now()-a;a=now();m=rawmin(C) if small else None
 A[s]=[L,dt,Y,dt2,m,now()-a]
 if small:
    assert isinstance(Y,list) and (m[0]==Y[0])==bool(Y[1])
    K['small']+=1;K['tight']+=bool(Y[1]);K['raw_states']+=m[1];K['recursive_states']+=Y[2]['states']
    if not Y[1]:print('gap',s,Y[0],m[0])
 if s.startswith(('unequal','shared','triple','context')):
    K['portfolio']+=best==z['degree'];K['rec']+=isinstance(Y,list) and bool(Y[1])
    K['portfolio_sec']+=dt;K['rec_sec']+=dt2
    if best>z['degree']:print('miss',s,best,z['degree'])
 if isinstance(Y,str):print('cap',s,Y)
print(K)
json.dump(A,open('audit.json','w'));print(now()-t,resource.getrusage(0).ru_maxrss)
