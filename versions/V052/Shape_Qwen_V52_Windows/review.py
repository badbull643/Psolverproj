"""Offline replay. No model required. Scores the proposals before any repair."""
import qwen52 as q
from engine import require,grammar,decode
import compare,verify
from collections import Counter
def review(path,p,write=False):
 with q.zipfile.ZipFile(path) as z:
  require(z.testzip() is None and len(z.namelist())==3)
  meta,R,C=[q.json.loads(z.read(k+'.json')) for k in ('manifest','records','checks')]
 cfg=meta['config'];require(cfg['plan']==q.sha(q.dump(p)) and cfg['weights']==q.WEIGHT and cfg['backend']==p['backend'])
 require(len(R)==len(p['jobs']) and C)
 for x in C:
  require(len(x['tests'])==2)
  for t in x['tests']:q.replay(q.CANARY,'obligation',t)
  a,b=x['tests'];require(max(abs(u-v) for u,v in zip(a[0]['raw'],b[0]['raw']))==x['delta']<=.05)
 summary={};details=[];repeats=[];seen={};first={}
 for r in p['rows']:
  A=r['answers'];code,n=verify.direct(A);opt=len(code);ans,_,_,H,F,solve=compare.cover(A)
  require(len(ans)==opt)
  group=summary.setdefault(r['group'],{})
  for name,rec in compare.controls(A,520026000+r['index']).items():
   c=group.setdefault(name,Counter());c['n']+=len(rec)
   c['optimal']+=sum(d is not None and len(x)==opt for x,d in rec)
   c['valid']+=sum(d is not None for x,d in rec)
  for job,x in zip(p['jobs'],R):
   if r['id']!=job['id']:continue
   require(x['run']==meta['run']);q.validate(p,job,x)
   a=job['arm'];t=x['trace'];ok=x['status']=='ok'
   selected=x['result']['code'] if ok else []
   valid=ok and x['result']['decoder'] is not None
   require(not valid or len(selected)>=opt)
   best=valid and len(selected)==opt
   left=F;lost=None
   for j,c in enumerate(selected):
    left&=~H[c]
    if lost is None and (j>=opt or solve(left,opt-j-1) is None):lost=j+1
   for ix,e in enumerate(t):
    tag=(job['prompt'],tuple(y['chosen'] for y in t[:ix]))
    if tag in seen:repeats.extend(abs(j-k) for j,k in zip(e['raw'],seen[tag]))
    seen[tag]=e['raw']
   item=dict(id=r['id'],arm=a,group=r['group'],optimum=opt,code=' '.join(selected),lost_at=lost)
   counts=dict(n=1,valid=int(valid),optimal=int(best),failed=int(not ok),signals=len(selected),digits=len(t),forced=sum(y['forced'] for y in t),versus_syntax=sum(y['changed'] for y in t),versus_raw=sum(y['changed_raw'] for y in t),forward=x['forward'],wall_ns=x['wall_ns'])
   group.setdefault(a,Counter()).update(counts);item.update(counts);details.append(item);first[r['id'],a]=best
  left,right=first[r['id'],'obligation'],first[r['id'],'syntax']
  group.setdefault('paired',Counter())['guided_only' if left>right else 'syntax_only' if right>left else 'ties']+=1
 print('Verified',len(R),'records. Setup seconds',sum(x['setup_ns'] for x in C)/1e9,'Repeated logits',len(repeats),'max difference',max(repeats,default=0))
 print(q.json.dumps(summary,indent=2))
 if write:
  with q.Path(path).with_suffix('.csv').open('w',newline='') as f:
   w=q.csv.DictWriter(f,fieldnames=list(details[0]));w.writeheader();w.writerows(details)
 return details
