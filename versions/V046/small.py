from experiment import *
from itertools import product
t=time.perf_counter()
G=[bytes(json.load(open('witness%d.json'%i))[4]) for i in [6,7]]
w=(1,)*4
for m in (0,1,2):
 v=(1,)*m;stats=Counter();example=None
 for H in product(range(8),repeat=1<<m):
    h=bytes(H)
    res=[]
    for g in G:
        z=last(sig(g,w),h,v);l=one(g,w,h,v,1);d=one(g,w,h,v,4);c=raw(bytes(y>>x&1 for y in h for x in g),w+v)
        res.append([z,l,d,c])
    stats['n']+=1
    for j,key in enumerate(['zero','onebit','two','raw']):stats[key]+=res[0][j]!=res[1][j]
    if res[0][2]!=res[1][2] and example is None:example=[H,res]
    if stats['n']%128==0:clear()
 print(m,stats,example,time.perf_counter()-t,resource.getrusage(0).ru_maxrss,flush=True)
