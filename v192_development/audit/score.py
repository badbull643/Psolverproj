"""Independent reference comparison and proof replay after primary."""
import collections,csv,time
from pathlib import Path
from psolve import base_engine as B,base_objects as O,mission as M,mission_engine as E
from psolve import discovery_engine as D,agenda_engine as A,composition_engine as N,synthesis_engine as S,lazy_engine as P,real_symbolic as Z,literal_eval as L,construct_unified as C
from score_v185 import construction,match
ROOT=Path(__file__).resolve().parents[1]
refs=E.read(ROOT/'cases/references.json');rows=[];ag=collections.defaultdict(collections.Counter)
def underlying(cert):
    a=O.Arena();w=a.unpack(cert);t,b=O.need(w,'proof',2)
    if b.op=='proof/inherited':
        route,c,value=O.need(b,b.op,3);return a.value(route),a.value(c)
    return b.op,None
for j in E.read(ROOT/'cases/jobs.json'):
 d=M.normalize(E.read(ROOT/j['input']))
 for mode in j['modes']:
  p=ROOT/'results'/j['cohort']/mode/j['id'];proc=E.read(p/'process.json');r=E.read(p/'answer.json') if (p/'answer.json').exists() else {}
  status=r.get('status','process_failure');verified=r.get('verified',False);ok=False;checked=False;reason=None;route=r.get('chosen')
  truth=refs.get(j['cohort'],{}).get(j['id'],{}).get('answer',j.get('expected'))
  try:
   if r:assert r['task_digest']==M.digest(d)
   if verified:
    cert=r['certificate']
    if route=='base':
     v,*_=B.verify(d,cert,j['cap'],time.monotonic()+30);assert E.norm(v)==r.get('answer');route,old=underlying(cert)
     if d['kind']=='construct':checked=bool(construction(d,dict(r,certificate=old)));ok=checked
     else:checked=True
    elif d['kind']=='construct':
     checked=bool(construction(d,r));C.verify(d,cert);ok=checked
    else:
     f={'discover':D.verify,'agenda':A.verify,'composed':N.verify,'synthesized':S.verify,'lazy':P.verify,'literal':L.verify,'real-cells':Z.verify,'real-box':Z.verify_box}[route]
     v,*_=f(d,cert,j['cap'],time.monotonic()+30);assert E.norm(v)==r['answer'];checked=True
    assert r['total_paid']<=j['cap']
   if d['kind']=='evaluate':ok=match(r.get('answer'),truth) and status=='certified_exact'
   elif j.get('expected')=='construction':ok=ok and status=='certified_construction'
  except Exception as ex:reason=repr(ex);ok=False;checked=False
  st=r.get('B_stats',{})
  row=dict(cohort=j['cohort'],id=j['id'],mode=mode,status=status,correct=bool(ok),checked=bool(checked),verified=verified,answer=r.get('answer'),reference=truth,chosen=route,native=route=='proof/evaluate',wall=proc['wall'],cpu=proc['cpu'],paid=r.get('total_paid',0),replay_error=reason,watchdog=proc['watchdog'],exit=proc['exit'],named=st.get('named',0),learned_invocations=st.get('learned_invocation',0),subtasks=st.get('subtask',0),shared_tasks=st.get('shared_task',0),B_nodes=r.get('B_nodes',0),failure=r.get('reason'))
  E.dump(p/'replay.json',row);rows.append(row);a=ag[j['cohort']+'/'+mode]
  for k,v in dict(total=1,checked_correct=bool(ok and checked),wrong_claim=bool(not ok and verified),replay_errors=bool(reason),process_failures=proc['exit']!=0 or proc['watchdog'],native=row['native'] and ok and checked,named=row['named'],learned_invocations=row['learned_invocations'],subtasks=row['subtasks'],shared_tasks=row['shared_tasks'],wall=row['wall'],cpu=row['cpu'],paid=row['paid']).items():a[k]+=v
  print(row['cohort'],row['id'],mode,status,ok,checked,reason,flush=True)
E.dump(ROOT/'aggregates.json',ag);E.dump(ROOT/'summary.json',dict(aggregates=ag,rows=rows))
with (ROOT/'outcomes.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
