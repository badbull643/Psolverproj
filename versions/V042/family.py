from search import *
t=perf_counter()
for k in (1,2):
 n=4*k+1;B=tuple(range(0,2*k+1,2));w=(1,)*(2*k+1)+tuple(range(2*k,0,-1))
 def f(x):
    for j in range(2*k):
        if x>>j&1:return x>>(2*k+1+j)&1
    return x>>(2*k)&1
 F=bytes(map(f,range(1<<n)))
 d,z,E,*ts=study(F,w,[B]);assert d==2*k+1 and E[0][1].index(d)==k
 json.dump([list(F),w,d,z,E,ts],open('family'+str(k)+'.json','w'))
 print(k,w,B,E[0][1],E[0][2],z,ts,flush=True)
print(perf_counter()-t,resource.getrusage(0).ru_maxrss)
