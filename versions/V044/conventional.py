from generator import create
from search import *
for n in (2,3):
 t=now=perf_counter();f,w=create(n);a=perf_counter()
 d,z,E,*dt=study(bytes(f),w,[tuple(i for i in range(6*n) if i//3%2==0)])
 print(n,a-t,d,z,E[0][1] if E else [d],dt,perf_counter()-t,resource.getrusage(0).ru_maxrss,flush=True)
 json.dump([d,z,E,dt],open(f'raw{n}.json','w'))
