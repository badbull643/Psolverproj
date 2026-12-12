from main import *
t=perf_counter()
for w in [(1,)*4,(1,2,3,4)]:
 z=Counter()
 for m in range(0,65536,2):
    F=bytes(m>>x&1 for x in range(16))
    a=independent(F,w);r=solve(F,w,'dyn',False);assert r[0]==a
    z['n']+=1;z['root']+=r[2].get('root',0);z['used']+=int(check(F,w,r)['blocks']>0)
 print(w,z,flush=True)
print(perf_counter()-t,resource.getrusage(0).ru_maxrss)
