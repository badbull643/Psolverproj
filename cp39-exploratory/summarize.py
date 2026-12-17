"""Compact post-run evidence. Never called by a candidate worker."""
import sys,json,hashlib,collections
from pathlib import Path
root=Path(__file__).resolve().parent;project=root.parent/'v212_self_application'
sys.path.insert(0,str(project/'engineering'))
import candidate_readiness as CR
sys.path.insert(0,str(project/'strict_source'))
from psolve import base_objects as O,curriculum as CU,construction_learning as CL,scoped_proof as C,worker,mission as M,base_engine as B,residual_unified as U
import time
a=O.Arena();meter=U.Meter(160_000_000,time.monotonic()+120)
plan=CR.read(root/'plan.json');ref=CR.read(root/'references.json');commit=CR.read(root/'commitment.json')
assert CR.sha((root/'references.json').read_bytes())==commit['reference_sha256']
assert CR.sha((root/'plan.json').read_bytes())==commit['plan_sha256']
assert worker.source_hash()==commit['source_sha256']
result=CR.read(root/'results.json');assert all(x['empty_start_verified'] and x['exit_code']==0 for x in result)
cold=[];proofs=[]
for i,(claim,label,row) in enumerate(zip(plan['cold'],ref['cold'],result[:-1])):
 dest=root/'out'/row['case'];r=CR.read(dest/'result.json');audit=CR.read(dest/'replay.json')
 certified=audit['status']=='replayed_claim'
 if certified:
  t=B.mission_task(a,M.normalize(claim));x,p=O.need(t,'task/evaluate',2);g=B.freeze_params(a,x,a.value(p))
  proof=a.unpack(r['certificate']);assert worker.replay_claim(a,meter,g,proof)
  proofs.append(dict(case=row['case'],claim=claim,certificate=r['certificate']))
 assert certified==bool(row['proofs_replayed'])
 assert not certified or label['truth']
 cold.append(dict(case=row['case'],claim=claim['term'],truth=label['truth'],certified=certified,paid=row['paid'],reason=row['reason'],log_hash=audit['log_hash'],replayed=certified))
dest=root/'out'/'curriculum';r=CR.read(dest/'result.json');audit=CR.read(dest/'replay.json')
assert audit['status']=='replayed_curriculum'
cp=CR.read(dest/'checkpoint.json');state=a.unpack(cp['state'])
history=state.args[3].args;catalogue=CU.choice_catalogue(a,state.args[4]);examples,entries=CL.verify_catalogue(a,meter,catalogue,64)
assert len(entries)==r['construction_definitions']==3
branches=[]
for report,raw in zip(audit['reports'],history):
 i=report['claim_ordinal'];q=raw.args[0].args[1];cert=raw.args[2]
 row=dict(report)
 if i is not None:
  claim=plan['curriculum']['tasks'][i]['mission'];truth=ref['curriculum'][i]['truth']
  row.update(claim=claim['term'],truth=truth)
  if row['outcome']=='certified':
   assert truth and C.replay(a,meter,q,cert)
   proofs.append(dict(case='curriculum',branch=row['branch'],claim=claim,task=a.pack(q),certificate=a.pack(cert)))
   row['witness_B']=O.show(cert.args[2])
 else:row['claim']='endogenous practice task'
 branches.append(row)
# Record exact provenance events, and all worklet slices/wakeups for compose.
counts=collections.defaultdict(collections.Counter);trace=collections.defaultdict(list);acquisitions=[]
keys=(b'construction_composition_',b'construction_choice_acquired',b'goal_construction_used',b'"lane":"compose"',b'"status":"structural_handoff_used"',b'"status":"structural_service_checked"')
with (dest/'events.jsonl').open('rb') as stream:
 for raw in stream:
  if not any(k in raw for k in keys):continue
  row=json.loads(raw);e=row['event']
  if e['status']!='curriculum_engine_event':continue
  b=e['branch'];v=e['event'];s=v['status']
  if s.startswith('construction_composition_') or s in ('construction_choice_acquired','goal_construction_used','structural_handoff_used','structural_service_checked') or v.get('lane')=='compose':counts[b][s]+=1
  if s in ('construction_choice_acquired','goal_construction_used','construction_composition_proposed','construction_composition_service_checked','construction_composition_demand'):acquisitions.append(dict(index=row['index'],hash=row['hash'],branch=b,event=v))
  if v.get('lane')=='compose':
   event={k:x for k,x in v.items() if k not in ('task','dependency')}
   if 'dependency' in v:event['dependency_op']=a.unpack(v['dependency']).op
   trace[b].append(dict(index=row['index'],hash=row['hash'],event=event))
for row in branches:
 b=row['branch'];row['observed_events']=dict(counts[b]);row['composition_worklet_trace']=trace[b]
out=dict(schema='cp39-exploratory-summary-1',commitment_sha256=CR.sha((root/'commitment.json').read_bytes()),engine_commit=commit['engine_commit'],source_sha256=commit['source_sha256'],exploratory_only=True,formal_independent_discovery=False,initial_libraries_empty_verified=True,all_certificates_replayed=True,wrong_certificates=0,cold=cold,curriculum=dict(paid=r['paid'],elapsed_seconds=result[-1]['elapsed_seconds'],log_hash=audit['log_hash'],log_events=audit['log_events'],preferred=r['preferred'],comparison=r['comparison'],construction_definitions=len(entries),construction_examples=len(examples),programs=r['programs'],grammar=r['grammar'],recursive_programs=r['recursive_programs'],branches=branches),learned_examples=[O.show(e.args[2]) for e in examples],acquired_construction_origins=[e.op for e in entries],acquired_construction_recipes=[O.show(e.args[1].args[1]) for e in entries],certificate_count=len(proofs),root_replay_paid=meter.paid)
CR.save(root/'SUMMARY.json',out)
CR.save(root/'PROOF_ARCHIVE.json',dict(schema='cp39-compact-proof-archive-1',source_sha256=commit['source_sha256'],proofs=proofs,construction_catalogue=a.pack(catalogue),source_event_receipts=acquisitions,limitations='Compact original B proof and construction receipts plus committed original event-chain indices. Full raw logs remain separate; hashes are not the logs.'))
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as fp:
  for b in iter(lambda:fp.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
CR.save(root/'ARTIFACT_HASHES.json',dict(original_raw_case_artifacts={p.relative_to(root).as_posix():dict(sha256=digest(p),bytes=p.stat().st_size) for p in sorted((root/'out').rglob('*')) if p.is_file()},notes='Original raw evidence retained in the execution workspace; large raw logs not mirrored into Git.'))
print('Proof archive certificates',len(proofs),'training origins',[e.op for e in entries], 'composition offers',sum(row['telemetry'].get('composition_offers',0) for row in branches),'uses',sum(row['telemetry'].get('composition_uses',0) for row in branches))
