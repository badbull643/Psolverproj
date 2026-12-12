"""Slow direct audit. No imports from the generator or solvers."""
from pathlib import Path
from functools import lru_cache
from itertools import combinations,permutations
import json,csv,math
from collections import Counter
from validate import read,valid,contradictions,impossible,outcomes,equation
def load(f):return json.loads(Path(f+'.json').read_text())
def ones(m):
    while m:
        k=m&-m;yield k.bit_length()-1;m-=k
def frac(x,p,d):
    return sum(1<<i for i,f in enumerate(monomials(p,d)) if x&f==f)
@lru_cache(None)
def monomials(p,d):return [f for f in range(1<<p) if f.bit_count()<=d]
def add(B,m):
    while m:
        j=m&-m
        if j not in B:B[j]=m;return True
        m^=B[j]
    return False
def dot(a,b):return (a&b).bit_count()&1
def polynomial(x):
    return 1|(x<<1)
C=Counter()
def replay_queries(D,r,degree):
    k,n,N,X,U,terms=D;p=len(X);B={j:{} for j in ones(U)}
    for P,w,j,h in r['trace']:
        C['queries']+=1
        if j is None:
            for L,E in terms:
                if L&w:assert impossible(list(E)+[(equation(X,a),b) for a,b in P])
        else:
            x,A=read(D,h)
            assert w&~A and all(dot(a,x)==b for a,b in P)
            assert w&terms[j][0] and all(dot(a,h)==b for a,b in terms[j][1])
            if degree is not None:
                f=polynomial(x) if degree==1 else frac(x,p,degree)
                gain=[i for i in ones(U&~A) if add(B[i],f)]
                assert any(w>>i&1 for i in gain)
                C['online_steps']+=1
def answer(t,x,raw=True):
    while len(t)>1:t=t[1+(x>>t[0]&1 if raw else dot(x,t[0]))]
    return t[0]
def independent(D,main,r,all2,parts):
    k,n,N,X,U,E=D;p=len(X);O=outcomes(D)
    A=[U]*(1<<p);can=[U]*(1<<p)
    def canonical(M):
        if k=='pick':return M&-M
        if k=='path':return next((w for w in O if not w&~M),0)
        # Reproduce the deterministic alternating path tie convention for the comparator only.
        owner={}
        def put(i,T):
            for j in range(n):
                if j not in T and (M>>(i*n+j))&1:
                    T.add(j)
                    if j not in owner or put(owner[j],T):owner[j]=i;return True
            return False
        for i in range(n):
            if not put(i,set()):return 0
        return sum(1<<(n*i+j) for j,i in owner.items())
    for h in range(1<<N):
        x,G=read(D,h);A[x]&=G;C['worlds']+=1
        if main:can[x]&=canonical(G)
    def mask(W):
        return [sum(1<<x for x,M in enumerate(W) if not w&~M) for w in O]
    M=mask(A);V=(1<<len(A))-1
    for typ in (['primitive','two'] if main else ['two']):
        sc,t=parts[typ]
        if t:
            for x,G in enumerate(A):assert answer(t,x,False)&~G==0
    @lru_cache(None)
    def side(a):return sum(1<<x for x in range(len(A)) if dot(a,x))
    def stop(b):return any(b&~s==0 for s in M)
    def can_split(b,q):return stop(b&side(q)) and stop(b&~side(q))
    successful=[q for q in range(1<<p) if can_split(V,q)]
    def one(B):return any(can_split(B,q) for q in range(1<<p))
    rank=0 if 0 in successful else 1 if successful else 2 if any(one(side(q)) and one(V^side(q)) for q in range(1,1<<p)) else -1
    assert parts['two'][0]==rank
    for arm,v in all2.items():
        assert rank==v['score']
        if v['plan']:
            for x,G in enumerate(A):assert not (answer(v['plan'],x,False)&~G)
        replay_queries(D,v,2)
    # Check degree-two span for each unavailable resource on every visible vector.
    B={i:{} for i in ones(U)}
    for j,h,f in all2['basis']['origin']:
        x,G=read(D,h)
        assert f&~E[j][0]==0 and not f&G and all(dot(q,h)==t for q,t in E[j][1])
        for i in ones(f):assert add(B[i],frac(x,p,2))
    for x,G in enumerate(A):
        m=frac(x,p,2)
        for i in ones(U&~G):
            assert not add(B[i],m)
            C['span_memberships']+=1
    if not main:return dict(two=rank)
    @lru_cache(None)
    def opt(b):
        if stop(b):return 0
        return min([1+max(opt(b&S),opt(b&~S)) for S in (side(1<<i) for i in range(p)) if b&S and b&~S]+[p+1])
    d=opt(V);d=d if d<=p else -1
    assert d==parts['primitive'][0]
    for a in ('v71','grouped','cascade','first','batch','joint','direct','canonical'):
        t=r[a]['result'];H=A if a!='canonical' else can
        if a=='canonical':assert (t is not None)==all(any(not w&~G for w in O) for G in H)
        else:assert (t is not None)==(d>=0)
        if t:
            def dep(t):return 0 if len(t)==1 else 1+max(dep(t[1]),dep(t[2]))
            if a!='canonical':assert d==dep(t)
            for x,G in enumerate(H):assert not answer(t,x)&~G
        v=r[a]
        if a in ('first','batch','joint'):
            replay_queries(D,v,d if d>=0 else p)
            def good(H):
                return any(all(not (w&~read(D,h)[1]) for h in H) for w in O)
            for P,H0 in v['cores']:
                assert not good(H0) and all(good(H0[:i]+H0[i+1:]) for i in range(len(H0)))
                assert all(all(dot(q,read(D,h)[0])==b for q,b in P) for h in H0)
                C['cores']+=1
            seen=0
            for z,H0 in v['pack']:
                bits=0
                for h in H0:bits|=read(D,h)[0]
                assert bits==z and not z&seen and not good(H0)
                seen|=z
            if d>=0:assert len(v['pack'])<=d
    for a in ('scan','point','hull','brute'):
        v=r[a];q=v['result']
        assert bool(successful)==(q is not None)
        if q:
            assert q[0] in successful
            assert all(not q[1+dot(x,q[0])]&~G for x,G in enumerate(A))
    out=dict(two=rank,d=d,short=min((q.bit_count() for q in successful),default=-1))
    if d>=0:
        F=[]
        for sel in range(1<<p):
            tests=[side(1<<i) for i in ones(sel)]
            if stop(V&~sum_or(tests)):
                F.append((len(tests),max([opt(T) for T in tests]+[0])))
        tau,h=min(F);assert tau<=d<=tau+h
        out.update(tau=tau,h=h)
    return out
def sum_or(L):
    b=0
    for x in L:b|=x
    return b
if __name__=='__main__':
    I=load('inputs');G=load('fresh');Z=load('depth2');r=load('records');T=load('projected');out={}
    for name,D in (I|G).items():
        sub=lambda B:{k.split(':')[1]:v for k,v in B.items() if k.startswith(name+':')}
        R=sub(r)
        if name in I:
            for a in ('point','hull'):
                v=R[a];q=v['result']
                if q!='cap':
                    valid(D,'xor',q);contradictions(D,v['reject'],q is None)
                    C['xor_certificates']+=len(v['reject'])
                replay_queries(D,v,1)
            if 'brute' in R:replay_queries(D,R['brute'],None)
        if D[2]<=15:out[name]=independent(D,name in I,R,sub(Z),sub(T))
    print(C)
    print('depth2 by d',Counter((v['d'],v['two']) for v in out.values() if 'd' in v))
    print('branch',Counter((v['tau'],v['d'],v['h']) for v in out.values() if 'tau' in v))
    print('slack',Counter(v['tau']+v['h']-v['d'] for v in out.values() if 'tau' in v))
    print('weights',Counter((v['short'],r[k+':point']['result'][0].bit_count()) for k,v in out.items() if v.get('short',-1)>=0))
    print('further stats',Counter(v['two'] for k,v in out.items() if k in G))
    Path('audit.json').write_text(json.dumps([out,dict(C)],sort_keys=True)+'\n')
