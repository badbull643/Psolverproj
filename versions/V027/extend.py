import time,json,itertools as it,resource
from inverse import build,join
U,K,_,_=json.load(open('inverse.json'))['latin'];X=json.load(open('latin6.json'))[3];V=[[v] for x,h,v,w in X]
def ties():return [[i,j] for i,j in it.combinations(range(len(V)),2) if V[i]==V[j]]
print(len(ties()),flush=True);out={}
for k in [5,6]:
 t=time.perf_counter();L,s=build(3,k,U,K);dt=time.perf_counter()-t;print(k,len(L),s,dt,flush=True)
 t=time.perf_counter();C=[]
 for i,(x,*_) in enumerate(X):
  R=[(a,b,x[a][b]) for a in range(6) for b in range(6)];new=[]
  for p in L:
   v,c=join(R,3,p);s['lookups']+=c;new.append(v)
  V[i]+=new;C.append(new)
 jt=time.perf_counter()-t
 print('join',jt,'ties',len(ties()),ties(),flush=True);out[k]=[L,s,dt,jt,C,ties()]
print(resource.getrusage(0).ru_maxrss);json.dump(out,open('extend.json','w'))
