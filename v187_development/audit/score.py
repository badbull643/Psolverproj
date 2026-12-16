"""Reference and independent replay scoring of every returned outcome."""
import collections,csv,json,time
from pathlib import Path
from psolve import mission as M,mission_engine as E,lazy_engine as P,real_symbolic as Z,literal_eval as L,residual_unified as U,construct_unified as C,program_engine as V
from score_v185 import construction,match
ROOT=Path(__file__).resolve().parents[1]
def main():
 refs=E.read(ROOT/'cases/references.json');rows=[];ag=collections.defaultdict(collections.Counter)
 for j in E.read(ROOT/'cases/jobs.json'):
  d=M.normalize(E.read(ROOT/j['input']))
  for mode in j['modes']:
   p=ROOT/'results'/j['cohort']/mode/j['id'];proc=E.read(p/'process.json');r=E.read(p/'answer.json') if (p/'answer.json').exists() else {}
   status=r.get('status','process_failure');verified=r.get('verified',False);ok=False;checked=False;reason=None
   truth=refs.get(j['cohort'],{}).get(j['id'],{}).get('answer',j.get('expected'))
   try:
    if r:assert r['task_digest']==M.digest(d)
    if verified:
     if d['kind']=='construct':
      checked=bool(construction(d,r));C.verify(d,r['certificate']);ok=True
     elif mode=='v185':
      rec=next(x for x in r['attempts'] if x.get('route')==r['chosen'] and x.get('verified'))
      if r['chosen']=='residual':v=U.verify(d,rec['certificate'],time.monotonic()+30);assert E.norm(v)==r['answer']
      else:assert E.replay_old(d,rec['legacy'],time.monotonic()+30)
      checked=True
     else:
      f={'program':V.verify,'lazy':P.verify,'literal':L.verify,'real-cells':Z.verify,'real-box':Z.verify_box}[r['chosen']]
      v,*_=f(d,r['certificate'],j['cap'],time.monotonic()+30);assert E.norm(v)==r['answer'];checked=True
    if d['kind']=='evaluate':ok=match(r.get('answer'),truth) and status in ('certified_exact','legacy_exact_claim','inherited_certified_claim')
    elif j.get('expected')=='construction':ok=ok and status=='certified_construction'
   except Exception as ex:reason=repr(ex);ok=False;checked=False
   c=r.get('certificate') or {};paid=r.get('total_paid',sum(a.get('total_paid',0) for a in r.get('attempts',[])))
   row=dict(cohort=j['cohort'],id=j['id'],mode=mode,status=status,correct=bool(ok),checked=bool(checked),verified=verified,answer=r.get('answer'),reference=truth,chosen=r.get('chosen'),wall=proc['wall'],cpu=proc['cpu'],paid=paid,replay_error=reason,watchdog=proc['watchdog'],exit=proc['exit'],training_overlap=j.get('training_overlap',False),
    templates=len(c.get('templates',{})),template_calls=len(c.get('template_calls',[])),projected_slots=sum(isinstance(x,dict) and x.get('op')=='congruence_carrier' for x in c.get('program',[])),source_assignments=c.get('source_assignments',0),carrier_assignments=c.get('carrier_assignments',0),states=c.get('stats',{}).get('states',0),component_splits=c.get('stats',{}).get('component_splits',0),interval_splits=c.get('stats',{}).get('interval_splits',0),region_closures=c.get('stats',{}).get('bound_closures',0),stage=r.get('stage'),failure=r.get('reason'))
   E.dump(p/'replay.json',row);rows.append(row);a=ag[j['cohort']+'/'+mode];a['total']+=1;a['correct']+=ok;a['checked_correct']+=bool(ok and checked);a['replay_errors']+=bool(reason);a['wrong_claim']+=bool(not ok and (verified or status in ('legacy_exact_claim','inherited_certified_claim')));a['wall']+=proc['wall'];a['cpu']+=proc['cpu'];a['paid']+=paid;a['template_calls']+=row['template_calls'];a['template_tasks']+=bool(row['template_calls'] and ok and checked);a['projected_slots']+=row['projected_slots'];a['process_failures']+=proc['exit']!=0 or proc['watchdog']
   print(row['cohort'],row['id'],mode,status,ok,checked,reason,flush=True)
 E.dump(ROOT/'summary.json',dict(aggregates=ag,rows=rows))
 E.dump(ROOT/'aggregates.json',ag)
 with (ROOT/'outcomes.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
 print(json.dumps(ag,indent=1))
if __name__=='__main__':main()
