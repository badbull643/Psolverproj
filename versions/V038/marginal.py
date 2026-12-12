import itertools,time,json
from collections import Counter
from functools import cache
def subsets(n,k):
    for j in range(k+1):
        for I in itertools.combinations(range(n),j):yield sum(1<<i for i in I)
def check(data,k,n):
    count=0
    for mask in subsets(n,k-1):
        obs=Counter((x&mask,v) for x,v in data)
        assert len(obs)==2**(mask.bit_count()+1) and len(set(obs.values()))==1
        count+=len(obs)//2
    return count
def function(x,r,k):
    j=x%2**r
    return ((x>>(r+k*j))%2**k).bit_count()%2
def costs(data,n):
    X=(1<<len(data))-1
    Q=[sum(1<<i for i,(x,v) in enumerate(data) if x>>j&1) for j in range(n)]
    V=sum(1<<i for i,(x,v) in enumerate(data) if v)
    @cache
    def go(M):
        if not M&V or not M&~V:return 0
        return 1+min(max(go(M&v),go(M&~v)) for v in Q if M&v and M&~v)
    def works(mask):
        D={}
        for x,v in data:
            if D.setdefault(x&mask,v)!=v:return False
        return True
    return go(X),next(m.bit_count() for m in subsets(n,n) if works(m))
t=time.perf_counter()
for r,k in [(1,2),(2,2),(2,3)]:
    n=r+(1<<r)*k
    for label,F in [('address',lambda x:function(x,r,k)),('parity',lambda x:x.bit_count()%2)]:
        data=[(x,F(x)) for x in range(1<<n)]
        print(n,label,check(data,k,n))
        if r==1:
            for p in [2,4,5]:
                D=[(x+(z<<n),v) for x,v in data for z in range(1<<p) if z.bit_count()%2==v]
                assert costs(D,n+p)==(min(p,n if label=='parity' else r+k),min(p,n))
                print('shares',p,check(D,k,n+p),costs(D,n+p))
# conditional children with equal range but unequal cost and unequal bias
for a in [0,1]:
    D=[(x,int(x==3) if a else int(x!=0)) for x in range(4)]
    print('AND/OR',a,set(v for _,v in D),costs(D,2))
out=json.load(open('all.json'))
by={f:d for f,d,*_ in out};hist=Counter()
def rest(f,i,b):
    return sum(((f>>(x&~(1<<i)|b<<i))&1)<<x for x in range(16))
for f in range(65536):
    p=rest(f,0,0);q=rest(f,0,1)
    if 0<p<65535 and 0<q<65535 and p.bit_count()==q.bit_count():
        hist[abs(by[p]-by[q])]+=1
print('equal histogram cost gaps',hist)
print(time.perf_counter()-t)
