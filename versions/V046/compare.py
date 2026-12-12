from compile2 import *
from itertools import product
start=time.perf_counter()
H=[bytes(x) for x in product(range(8),repeat=4)]
W=(1,)*4;V=(1,)*2
for d,M in zip([6,7],MS):
 g=bytes(json.load(open('witness%d.json'%d))[4])
 costs=[]
 for name in ['compiled','ondemand','raw']:
    a=time.perf_counter();R=[]
    for j,h in enumerate(H):
        if j%256==0:
            for f in (raw,one,prefix,last,finish,split,value):f.cache_clear()
        if name=='compiled':r=value(M,h,V)
        if name=='ondemand':r=one(g,W,h,V,4)
        if name=='raw':r=raw(bytes(y>>i&1 for y in h for i in g),W+V)
        R.append(r)
    print(d,name,time.perf_counter()-a,Counter(R),resource.getrusage(0).ru_maxrss,flush=True)
    costs.append(R)
 assert costs[0]==costs[1]
 print('cap penalties',sum(x!=y for x,y in zip(costs[0],costs[2])),flush=True)
 json.dump(costs,open('compare%d.json'%d,'w'))
print(time.perf_counter()-start)
