"""Read completed curriculum report events only, never influence the worker.

This is fresh per-certificate replay; full session/custody replay is the
separate frozen campaign verifier and requires a retained terminal output.
"""
import json,sys,hashlib,collections,time
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'v212_self_application'/'strict_source'))
from psolve import base_objects as O, scoped_proof as C, worker as W, residual_unified as U
p=root/'out'/'curriculum'/'events.jsonl'
prev='0'*64;n=0;rows=[];startup=None;starts={}
with p.open('rb') as f:
 for raw in f:
  if not raw.endswith(b'\n'): break
  r=json.loads(raw);h=r.pop('hash')
  if r['prev']!=prev or r['index']!=n or W.digest(r)!=h:raise ValueError('curriculum log prefix mismatch')
  e=r['event'];prev=h;n+=1
  if e['status']=='curriculum_startup':
   startup={k:e[k] for k in ('initial_programs','initial_grammar','initial_recursive','initial_receipts','initial_policy')}
   assert startup==dict(initial_programs=0,initial_grammar=0,initial_recursive=0,initial_receipts=0,initial_policy=None)
  if e['status']=='curriculum_task_start':starts[e['branch']]=dict(role=e['role'],mode=e['mode'],inherited_programs=e['inherited_programs'],inherited_grammar=e['inherited_grammar'],inherited_recursive=e['inherited_recursive'],initial_checked_tasks=e['initial_checked_tasks'])
  if e['status']!='curriculum_task_finished':continue
  a=O.Arena();report=a.unpack(e['report']);mission=report.args[0].args[1];cert=report.args[2];cat=report.args[7]
  row=dict(branch=e['branch'],**starts[e['branch']],outcome=e['outcome'],term=str(a.to_term(mission.args[0])),paid=e['total_branch_paid'],telemetry=e['telemetry'],event_index=r['index'],event_hash=h,post_programs=len(cat.args[0].args[0].args),post_grammar=len(cat.args[1].args[0].args))
  row['grammar']=[dict(name=z.args[0].atom,body=a.value(z.args[1]),arity=z.args[2].atom) for z in cat.args[1].args[0].args]
  row['replay']='not-a-certificate'
  if e['outcome']=='certified':
   m=U.Meter(8000000,time.monotonic()+120)
   assert W.replay_claim(a,m,mission.args[0],cert)
   row['replay']='replayed-claim';row['replay_paid']=m.paid
   if cert.args[1].atom=='exists-intro':row['witness']=str(a.to_term(cert.args[2].args[0]))
   row['certificate_wire']=a.pack(cert)
  rows.append(row)
out=dict(exploratory_only=True,primary_discovery=False,checked_full_session=False,startup=startup,log_prefix_hash=prev,log_prefix_events=n,completed=rows)
(root/'curriculum-prefix.json').write_text(json.dumps(out,indent=2)+'\n')
for z in rows:print(z['branch'],z['role'],z['mode'],z['outcome'],z.get('witness'),z['paid'],z['replay'],z['post_programs'],z['post_grammar'])
