"""Reference compare and replay only after primary."""
import collections,csv,time
from pathlib import Path
from psolve import base_engine as B,base_objects as O,strategy_engine as S,mission as M,mission_engine as E
from score_v185 import construction,match
ROOT=Path(__file__).resolve().parents[1]
refs=E.read(ROOT/'cases/references.json');rows=[];ag=collections.defaultdict(collections.Counter)
library=E.read(ROOT/'library.json')
def underlying(cert):
 a=O.Arena();w=a.unpack(cert);t,b=O.need(w,'proof',2)
 if b.op=='proof/inherited':
  route,c,value=O.need(b,b.op,3);return a.value(route),a.value(c),0,0
 if b.op=='proof/strategy-evaluate':
  p,*_=O.need(b,b.op,4)
  admitted=set()
  for wire in library:
   q=a.unpack(wire);task,_=O.need(q,'proof',2);claim,=O.need(task,'task/name',1);o,v=O.need(claim,'claim',2);st,=O.need(o,'task/strategy-valid',1);admitted.add(st)
  def counts(q,context=False):
   if q in admitted:return (1,int(context))
   if q.op=='strategy/context':return counts(q.args[1],True)
   if q.op=='strategy/compose':
    x,y=counts(q.args[0],context),counts(q.args[1],context);return x[0]+y[0],x[1]+y[1]
   return 0,0
  n,k=counts(p);return b.op,None,n,k
 return b.op,None,0,0
for j in E.read(ROOT/'cases/jobs.json'):
 d=M.normalize(E.read(ROOT/j['input']))
 for mode in j['modes']:
  p=ROOT/'results'/j['cohort']/mode/j['id'];proc=E.read(p/'process.json');r=E.read(p/'answer.json') if (p/'answer.json').exists() else {}
  status=r.get('status','process_failure');verified=r.get('verified',False);ok=False;checked=False;reason=None;route=r.get('chosen');matches=contexts=0
  truth=refs.get(j['cohort'],{}).get(j['id'],{}).get('answer',j.get('expected'))
  try:
   if r:assert r['task_digest']==M.digest(d)
   if verified:
    cert=r['certificate'];f=B.verify if mode=='baseline' else S.verify
    v,*_=f(d,cert,j['cap'],time.monotonic()+30);assert E.norm(v)==r.get('answer');route,old,matches,contexts=underlying(cert)
    if d['kind']=='construct':checked=bool(construction(d,dict(r,certificate=old)));ok=checked
    else:checked=True
    assert r['total_paid']<=j['cap']
   if d['kind']=='evaluate':ok=match(r.get('answer'),truth) and status=='certified_exact'
   elif j.get('expected')=='construction':ok=ok and status=='certified_construction'
  except Exception as ex:reason=repr(ex);ok=False;checked=False
  st=r.get('B_stats',{})
  row=dict(cohort=j['cohort'],id=j['id'],mode=mode,status=status,correct=bool(ok),checked=bool(checked),verified=verified,answer=r.get('answer'),reference=truth,chosen=route,strategy=route=='proof/strategy-evaluate',wall=proc['wall'],cpu=proc['cpu'],paid=r.get('total_paid',0),replay_error=reason,watchdog=proc['watchdog'],exit=proc['exit'],strategy_steps=st.get('strategy_steps',0),strategy_named=st.get('strategy_named',0),strategy_macro_uses=st.get('strategy_learned_uses',0),library_structural_matches=matches,contextual_library_matches=contexts,strategy_edges=st.get('strategy_edges',0),strategy_expanded=st.get('strategy_expanded',0),strategy_merged=st.get('strategy_merged',0),strategy_context_macros=st.get('strategy_context_macros',0),alloc_exhausted=st.get('strategy_allocation_exhausted',0),failure=r.get('reason'))
  E.dump(p/'replay.json',row);rows.append(row);a=ag[j['cohort']+'/'+mode]
  for k,v in dict(total=1,checked_correct=bool(ok and checked),wrong_claim=bool(not ok and verified),replay_errors=bool(reason),process_failures=proc['exit']!=0 or proc['watchdog'],strategy=row['strategy'] and ok and checked,strategy_steps=row['strategy_steps'],strategy_named=row['strategy_named'],strategy_macro_uses=row['strategy_macro_uses'],contextual_library_matches=row['contextual_library_matches'],strategy_edges=row['strategy_edges'],strategy_expanded=row['strategy_expanded'],strategy_merged=row['strategy_merged'],alloc_exhausted=row['alloc_exhausted'],wall=row['wall'],cpu=row['cpu'],paid=row['paid']).items():a[k]+=v
  print(row['cohort'],row['id'],mode,status,ok,checked,reason,flush=True)
E.dump(ROOT/'aggregates.json',ag);E.dump(ROOT/'summary.json',dict(aggregates=ag,rows=rows))
with (ROOT/'outcomes.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
