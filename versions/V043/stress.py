from search import *
import random
rng=random.Random(430011)
def gen(n,k,style):
 if style==0:return [rng.randrange(k) for _ in range(1<<n)]
 if style==1:
    leaves=[rng.randrange(k) for _ in range(n+1)]
    return [leaves[(x&-x).bit_length()-1 if x else n] for x in range(1<<n)]
 a=[rng.randrange(k) for i in range(4)]
 for j in range(2,n):
    b=rng.randrange(j)
    if rng.randrange(2):e=[rng.randrange(k) for i in range(2)]
    else:e=[rng.randrange(k)]*2
    a+=[e[x>>b&1] for x in range(1<<j)]
 return a
t=perf_counter();stats=Counter()
with open('stress.jsonl','w') as out:
 for i in range(3200):
    m=3+i%2;n=3;style=(i//2)%3
    while True:
        g=gen(m,3,style);h=gen(n,8,rng.randrange(3))
        if len(set(g))==3 and len({tuple(y>>j&1 for y in h) for j in range(3)})==3:break
    F=bytes(y>>j&1 for y in h for j in g)
    w=tuple(rng.randrange(1,7) for _ in range(m+n)) if i%4<2 else (1,)*(m+n)
    d,z,E,*dt=study(F,w,[tuple(range(m))]);stats.update(z)
    print(json.dumps([g,h,w,d,E,dt]),file=out)
    if i%500==0:print(i,stats,perf_counter()-t,flush=True)
print(stats,perf_counter()-t,resource.getrusage(0).ru_maxrss)
