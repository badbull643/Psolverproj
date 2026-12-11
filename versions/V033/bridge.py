from methods import *
from itertools import combinations
def vote(w):
    N=1<<len(w)
    f=[int(sum(v for i,v in enumerate(w) if x>>i&1)*2>sum(w)) for x in range(N)]
    return f,[x if y else x^(N-1) for x,y in enumerate(f)]
def predicted(f):
    N=len(f);Q=range(N)
    diff=[bytes(y^f[x^v] for x,y in enumerate(f)) for v in Q]
    ok=[]
    def rec(b,lo,used):
        ok.append(b)
        for v in range(1,N):
            p=v&-v
            if p>lo and not p&used and all(all(a==diff[u][x^v] for x,a in enumerate(diff[u])) for u in b):
                rec(b+(v,),p,used|v)
    rec((),0,0)
    return ok
t=clock();d=json.load(open('challenge.json'))
records=[];alln=0
for w in [[1]*n for n in (3,5,7)]+[r['w'] for n in ('5','6') for r in d[n]]:
    f,a=vote(w)
    st=clock();ok,k=scan(a,True);a1=clock()-st
    st=clock();pr=predicted(f);a2=clock()-st
    st=clock();full,total=scan(a,False);a3=clock()-st
    assert pr==ok==full
    alln+=total
    records.append([w,len(ok),k,total,a1,a2,a3])
save('bridge.json',records)
print(len(records),alln,[sum(r[i] for r in records) for i in (2,4,5,6)])
for k in range(1,5):
    w=[1]+[1<<i for i in range(k) for _ in range(2)]
    f,a=vote(w);n=len(w)
    for i in range(n):
        for x in range(1<<n):
            if x>>i&1:f[x]^=f[x^(1<<i)]
    degree=max(x.bit_count() for x,y in enumerate(f) if y)
    assert degree==k+1
    for x,y in enumerate(a):
        j=0
        for i in range(1,n,2):
            if ((x>>i)^(x>>(i+1)))&1==0:j=i
        assert y>>j&1
    r=n-max(map(len,scan(a,True)[0])) if n<=7 else None
    assert r is None or r==k
    print(w,degree,r)
print(clock()-t,resource.getrusage(0).ru_maxrss)
