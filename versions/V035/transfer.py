from run import *
t=clock()
G=[[2,4,7],[8,16,32,64,121]]
r=solve(6,G,True,4)
print('3+5',r.get('depth'),r['seconds'],r['roots'])
N=(1<<64)-1
Q=[sum(1<<x for x in range(64) if (x&q).bit_count()%2) for q in range(64)]
M=[[Q[v>>1]^(N if v&1 else 0) for v in A] for A in G]
@cache
def possible(X,d):
    if all(any(X&v==X for v in A) for A in M):return True
    if not d:return False
    return any(possible(X&v,d-1) and possible(X^(X&v),d-1) for v in Q if X&v and X&v!=X)
assert possible(N,4)==('depth' in r)
print('direct',possible(N,4),possible.cache_info())
out={'blocks':r}
for k in range(3,11):
    F=fixed([[(8<<i),(8<<i)+1,2,4,7] for i in range(k)])
    assert F['local'][0]==k and F['joint'][0]==2
    out[k]=F
json.dump(out,open('transfer.json','w'))
print('wall RSS',clock()-t,resource.getrusage(0).ru_maxrss)
