import collections,csv,json,time
from pathlib import Path
from psolve import mission as M,mission_engine as E,program_engine as P,literal_eval as L,residual_unified as U,construct_unified as C
from score_v185 import construction,match
ROOT=Path(__file__).resolve().parents[1]
def main():
 refs=E.read(ROOT/'cases/references.json');rows=[];ag=collections.defaultdict(collections.Counter)
 for j in E.read(ROOT/'cases/jobs.json'):
  d=M.normalize(E.read(ROOT/j['input']))
  for mode in j['modes']:
   out=ROOT/'results'/j['cohort']/mode/j['id'];p=E.read(out/'process.json');r=E.read(out/'answer.json') if (out/'answer.json').exists() else {}
   status=r.get('status','process_failure');verified=r.get('verified',False);ok=False;checked=False;reason=None;calls=r.get('calls',[])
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
     elif r['chosen']=='program':
      v,paid,_=P.verify(d,r['certificate'],j['cap'],time.monotonic()+30);assert E.norm(v)==r['answer'];checked=True
     elif r['chosen']=='literal':
      v,paid=L.verify(d,r['certificate'],j['cap'],time.monotonic()+30);assert E.norm(v)==r['answer'];checked=True
    if d['kind']=='evaluate':
     ok=match(r.get('answer'),truth) and status in ('certified_exact','legacy_exact_claim','inherited_certified_claim')
    elif j.get('expected')=='construction':ok=ok and status=='certified_construction'
   except Exception as ex:reason=repr(ex);ok=False;checked=False
   paid=r.get('total_paid',sum(a.get('total_paid',0) for a in r.get('attempts',[])))
   complete=[c for c in calls if c['complete'] and c['executed']>1]
   c=r.get('certificate') or {};rep=c.get('representation') or {}
   row=dict(cohort=j['cohort'],id=j['id'],mode=mode,status=status,correct=bool(ok),checked=bool(checked),verified=verified,answer=r.get('answer'),reference=truth,chosen=r.get('chosen'),wall=p['wall'],cpu=p['cpu'],paid=paid,replay_error=reason,watchdog=p['watchdog'],exit=p['exit'],training_overlap=j.get('training_overlap',False),calls=len(calls),complete_calls=len(complete),macro_steps=sum(a['executed'] for a in complete),partial_calls=sum(not x['complete'] for x in calls),derived_slots=rep.get('derived_slots',0),source_assignments=rep.get('candidate_assignments',0),eliminations=len(c.get('trace',[])),quotients=sum(isinstance(a,dict) and a.get('op')=='quotient' for a in c.get('program',[])),stage=r.get('stage'),failure=r.get('reason'))
   E.dump(out/'replay.json',row);rows.append(row);a=ag[j['cohort']+'/'+mode];a['total']+=1;a['correct']+=ok;a['checked_correct']+=bool(ok and checked);a['replay_errors']+=bool(reason);a['wrong_claim']+=bool(not ok and (verified or status in ('legacy_exact_claim','inherited_certified_claim')));a['wall']+=p['wall'];a['cpu']+=p['cpu'];a['paid']+=paid;a['complete_calls']+=len(complete);a['macro_steps']+=row['macro_steps'];a['complete_tasks']+=bool(complete) and ok and checked;a['partial_calls']+=row['partial_calls'];a['quotients']+=row['quotients'];a['process_failures']+=p['exit']!=0 or p['watchdog']
   print(row['cohort'],row['id'],mode,status,ok,checked,reason,flush=True)
 E.dump(ROOT/'summary.json',dict(aggregates=ag,rows=rows))
 E.dump(ROOT/'aggregates.json',ag)
 with (ROOT/'outcomes.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
 print(json.dumps(ag,indent=1))
if __name__=='__main__':main()
