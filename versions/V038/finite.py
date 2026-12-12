import json,time,random,resource
from functools import cache,reduce
from operator import and_
from collections import Counter
clock=time.perf_counter
def transform(F):
    h=1;v=[1-2*x for x in F]
    while h<len(v):
        for i in range(0,len(v),2*h):
            for j in range(i,i+h):v[j],v[j+h]=v[j]+v[j+h],v[j]-v[j+h]
        h*=2
    return tuple((i,x) for i,x in enumerate(v) if x)
def restrict(P,q,bit):
    out={}
    for s,a in P:
        k=s&~q
        out[k]=out.get(k,0)+(-a if bit and s&q else a)
    return tuple(sorted((s,v) for s,v in out.items() if v))
def engine(w,filtered):
    W=[0]
    for c in w:W+= [x+c for x in W]
    @cache
    def search(P,b):
        if len(P)==1 and P[0][0]==0:return -1
        if b<=0:return 0
        alive=0;forced=len(W)-1
        for s,a in P:
            alive|=s
            if filtered:
                if W[s]>b:return 0
                if W[s]==b:forced&=s
        opts=alive&forced;wins=0
        while opts:
            q=opts&-opts;opts-=q;z=b-W[q]
            if z>=0 and search(restrict(P,q,0),z) and search(restrict(P,q,1),z):wins|=q
        return wins
    def run(P):
        for b in range(sum(w)+1):
            ans=search(P,b)
            if ans:return b,ans if ans>0 else 0
        raise AssertionError
    return run,search
def reference(w):
    N=1<<len(w);X=(1<<N)-1
    Q=[sum(1<<x for x in range(N) if x>>i&1) for i in range(len(w))]
    def ref(f):
        @cache
        def opt(S):
            if not S&f or S&f==S:return 0,0
            best=10**6;roots=0
            for i,q in enumerate(Q):
                if not S&q or S&q==S:continue
                val=w[i]+max(opt(S&q)[0],opt(S&~q)[0])
                if val<best:best=val;roots=0
                if val==best:roots|=1<<i
            return best,roots
        z=opt(X);opt.cache_clear();return z
    return ref
def weighted():
    R=random.Random(3801)
    for n in [5,6,7]:
        for j in range(30):
            w=[R.randint(1,4) for _ in range(n)]
            def tree(V):
                if not V or (len(V)<n and R.random()<.3):return R.randrange(2)
                q=R.choice(V);L=[v for v in V if v!=q]
                return q,tree(L),tree(L)
            def read(T,x):
                while type(T)==tuple:T=T[1+((x>>T[0])&1)]
                return T
            if j%2:
                T=tree(list(range(n)));f=sum(read(T,x)<<x for x in range(1<<n))
            else:f=R.getrandbits(1<<n)
            yield n,j,w,f
def test(w,F):
    n=len(w);T=Counter();stats=Counter();ref=reference(w)
    arms=[engine(w,k) for k in (False,True)]
    rows=[]
    for j,f in enumerate(F):
        t=clock();P=transform([(f>>i)&1 for i in range(1<<n)]);T['transform']+=clock()-t
        t=clock();d,roots=ref(f);T['reference']+=clock()-t
        for k in (j%2,1-j%2):
            t=clock();r=arms[k][0](P);T[['plain','bound'][k]]+=clock()-t
            assert r==(d,roots)
        L=[(sum(z for i,z in enumerate(w) if s>>i&1),s) for s,v in P]
        b=max(t for t,s in L);m=reduce(and_,[s for t,s in L if t==b])
        rows.append((f,d,roots,b,m))
        stats['count']+=1
        if not d:stats['constant']+=1;continue
        stats['gap']+=d>b
        stats['tight']+=d==b
        stats['passes_but_impossible']+=int(bool(m) and d>b)
        stats['false_roots_at_tight']+=int(d==b and m!=roots)
        stats['unique_forced']+=int(d==b and m.bit_count()==1)
        if d==b:assert roots&~m==0
    for a,k in zip(arms,['plain','bound']):
        T[k+'_states']=a[1].cache_info().misses;a[1].cache_clear()
    return rows,stats,T
if __name__=='__main__':
    start=clock();A,S,T=test([1]*4,range(65536));print(S,T)
    json.dump(A,open('all.json','w'))
    print('false examples',next((r for r in A if r[1]>r[3] and r[4]),None),next((r for r in A if r[1]==r[3] and r[2]!=r[4]),None))
    D=[];S=Counter();T=Counter()
    for n,j,w,f in weighted():
        A,s,t=test(w,[f]);S.update(s);T.update(t);D.append([n,j,w,A[0],s,t])
    json.dump(D,open('weighted.json','w'));print(S,T);print(clock()-start,resource.getrusage(0).ru_maxrss)
