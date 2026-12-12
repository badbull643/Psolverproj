from search import *
from generator import create
for N in (1,2):
 f,w=create(N);B=tuple(i for i in range(6*N) if i//3%2==0)
 t=perf_counter();r=study(bytes(f),w,[B]);print(N,r[0],r[1],r[2][0][1:3] if r[2] else [],r[3:],perf_counter()-t,resource.getrusage(0).ru_maxrss,flush=True)
 assert r[0]==5*N+4
 json.dump(r,open(f'raw{N}.json','w'))
