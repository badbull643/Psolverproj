from profiles import *
import random
rng=random.Random(451166)
def run():
 seen={};found={};cases=[]
 for m in [3,4,5]:
    w=(1,)*m
    for j in range(25000):
        if m==3 and j>=3**8:break
        g=bytes((j//3**i)%3 for i in range(8)) if m==3 else bytes(rng.randrange(3) for _ in range(1<<m))
        if len(set(g))!=3:continue
        p=info(g,w)
        if j%100==0:info.cache_clear();split.cache_clear()
        if p not in seen:seen[p]=set()
        if len(seen[p])<20:seen[p].add(g)
 print('profiles',len(seen),sum(map(len,seen.values())),flush=True)
 for m,w in [(3,(1,)*3),(4,(1,)*4),(5,(1,)*5)]:
    for h,v in [(bytes([0,1,2,4]),(1,1)),(bytes([1,2,4,4]),(3,2)),(bytes([1,2,2,1,1,4,4,1]),(1,)*3)]+[(bytes(rng.randrange(8) for _ in range(8)),(1,)*3) for _ in range(14)]:
        if len({tuple(x>>i&1 for x in h) for i in range(3)})<3:continue
        for p,L in seen.items():
            vals={}
            for g in sorted(L):
                if len(g)!=1<<m:continue
                f=bytes(x>>i&1 for x in h for i in g)
                D=raw(f,w+v);Q=drop(g,w,h,v)
                for label,z in [('D',D),('Q',Q)]:
                    if label in vals and vals[label][0]!=z and label not in found:
                        found[label]=[list(p),list(h),list(v),list(w),vals[label],(z,list(g))]
                        print(label,found[label],flush=True)
                    vals[label]=(z,list(g))
                if len(found)==2:return found
            for fn in (raw,drop,split):fn.cache_clear()
 return found
t=time.perf_counter();json.dump(run(),open('collision.json','w'));print(time.perf_counter()-t,resource.getrusage(0).ru_maxrss)
