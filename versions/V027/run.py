import json,time,statistics,resource,sys
from engine import solve,refine,iso
from inputs import graphs,dev,encode
clock=time.perf_counter;start=clock()
D=dev();R,G=graphs();print(sys.version,len(D),len(R),len(G),clock()-start,flush=True)
json.dump([D,R,G],open('data.json','w'))
arms={'fixed':lambda d:solve(d,False),'guide':lambda d:solve(d,True),'refine':refine}
def run(d):
 out={};order=list(arms)
 for j in range(3):
  for m in order[j:]+order[:j]:
   t=clock();result=arms[m](d);dt=clock()-t
   z=out.setdefault(m,[result,[]]);assert z[0]==result;z[1].append(dt)
 assert out['fixed'][0]['depth']==out['guide'][0]['depth']
 assert out['refine'][0]['proved']==('expr' in out['fixed'][0])
 return out
with open('raw.jsonl','w') as f:
 for name,d in D:
  z=run(d);print(json.dumps([name,'dev',z]),file=f,flush=True)
 for i,(name,A,B) in enumerate(G):
  if i%50==0:print(i,clock()-start,flush=True)
  timings=[]
  for _ in range(3):
   t=clock();p=iso(A,B);timings.append(clock()-t)
  for mark in [False,True]:
   t=clock();d=encode(A,B,mark);et=clock()-t
   z=run(d);print(json.dumps([name,'marked' if mark else 'plain',z,p,timings,et]),file=f,flush=True)
   if 'expr' in z['guide'][0]:
    assert p[0] is None
    break
print('total seconds',clock()-start,'peak KiB',resource.getrusage(0).ru_maxrss)
