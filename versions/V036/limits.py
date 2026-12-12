from functools import cache
import itertools,json,small,time
t=time.perf_counter()
@cache
def cut(n):
    if n==1:return 0
    return min(j*(n-j)+max(cut(j),cut(n-j)) for j in range(1,n//2+1))
for n in range(1,257):
    assert 3*cut(n)>=n*n-1
    if n&(n-1)==0:
        assert 3*cut(n)==n*n-1
        print(n,n-1,cut(n))
V=[1,0,0,0]
for i,(x,y) in enumerate(itertools.combinations(range(4),2)):
    V[x]^=2<<i;V[y]^=2<<i
X=(1<<64)-1
Q=[sum(1<<x for x in range(64) if (x&q).bit_count()%2) for q in range(64)]
Y=[Q[v>>1]^(X if v&1 else 0) for v in V]
@cache
def opt(M,d):
    if any(v&M==M for v in Y):return 0
    if not d:return 999
    return min(i.bit_count()+max(opt(M&v,d-1),opt(M&~v,d-1)) for i,v in enumerate(Q) if M&v and M&~v)
data={}
for d in range(2,7):
    b=opt(X,d)
    ref={q for q in range(1,64) if q.bit_count()+max(opt(X&Q[q],d-1),opt(X&~Q[q],d-1))==b}
    P,c,_=small.solve([V],6,d,b,'bound')
    assert set(P)==ref
    data[d]=[b,sorted(ref),c]
    print('K4',d,b,len(ref))
print(time.perf_counter()-t)
json.dump(data,open('limits.json','w'))
