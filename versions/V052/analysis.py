import json,sys,collections,time
from pathlib import Path
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'kit'))
import derive
from engine import *
from verify import language,valid
from itertools import combinations
def info(a):
 cnt=collections.Counter()
 for r in a:
  n,m,h,g=(r[k]['n'] for k in ('raw','affine','pair','deep'))
  cnt.update(n=1,raw=n,affine=m,pair=h,below_raw=int(n>h),below_affine=int(m>h),above_affine=int(m<h),
     deep_improves=int(g!=None and g<h),deep_extra_one=int(g==1 and h>1),
     greedy=int(r['policies']['greedy'][0]['optimal']),guided=int(r['policies']['greedy_guided'][0]['optimal']),
     early_commitment=int(r['fixed']>h),invalid_pairs=int(not r['onlypairs']['valid']),
     extra_reads=int(r['pair']['proof']['cost']['distinct']>n),
     raw_better_uses=int(r['pair']['proof']['cost']['uses']>n))
 print(dict(cnt))
def batch(folder=R):
 sets=[list(map(json.loads,(folder/f'{i}.jsonl').read_text().splitlines())) for i in [520026,520048]]
 seen=set();out=[]
 for num,a in enumerate(sets):
  distinct={tuple(r['task']['answers']):r for r in a}
  print('batch',num);info(a);print('distinct');info(distinct.values())
  fresh=[v for x,v in distinct.items() if x not in seen]
  print('distinct and unseen');info(fresh)
  seen.update(distinct)
  for r in a:
   A=r['task']['answers']
   t=time.perf_counter_ns();obj=derive.derive(A);t2=time.perf_counter_ns()
   derive.check(A,obj);t3=time.perf_counter_ns()
   val,tries=derive.oracle(A);t4=time.perf_counter_ns()
   assert (len(obj['inputs']) if obj else None)==val
   assert r['deep']['n'] not in [0,1] or obj!=None
   out.append(dict(batch=num,task=r['task']['id'],operation=obj,extra=bool(obj and r['deep']['n'] not in [0,1]),tries=tries,ns=[t2-t,t3-t2,t4-t3]))
  records=out[-128:]
  print('Local operation <=1 bit',sum(bool(r['operation']) for r in records),'extra',[r['task'] for r in records if r['extra']])
  print('time ms', [sum(x['ns'][i] for x in records)/1e6 for i in range(3)])
 rows=json.loads((R/'kit/LOCK.json').read_bytes())['rows']
 for group in ['primary','challenge']:
  scores=[sets[0][row['index']] for row in rows if row['group']==group]
  print('live',group);info(scores)
  print('room',sum(0<r['room']['gkeeps']<r['room']['guided'] for r in scores))
  for r in scores:
   # Recheck the cost-preserving first signals by a direct traversal of all optimal sets.
   G=language('pair');A=r['task']['answers'];k=r['pair']['n']
   safe=set()
   for code in combinations(G,k):
    if valid(A,G,code):safe.update(code)
   legal=set(options(A,grammar(),[],True)[0])
   assert len(safe)==r['room']['keeps'] and len(safe&legal)==r['room']['gkeeps']
 print('distinct live tasks',len(set(tuple(x['answers']) for x in rows)))
 print('all distinct',len(seen))
 (folder/'extension.json').write_text(json.dumps(out))
if __name__=='__main__':batch()
