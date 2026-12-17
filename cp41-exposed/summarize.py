"""Post-run external summary; never mounted in the candidate."""
import collections,hashlib,json,sys,time
from pathlib import Path
root=Path(sys.argv[1]).resolve();sys.path.insert(0,str(root/'stage'/'source'))
from psolve import base_objects as O,construction_composition as CO,construction_learning as CL,curriculum as CU,scoped_proof as C,worker,residual_unified as U
def read(p):return json.loads(p.read_bytes())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,separators=(',',':'))+'\n')
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
 return dict(sha256=h.hexdigest(),bytes=p.stat().st_size)
a=O.Arena();m=U.Meter(160_000_000,time.monotonic()+120)
r=read(root/'out'/'result.json');audit=read(root/'replay.json');data=read(root/'input.json')
assert worker.source_hash()==r['identity']['source'] and audit['status']=='replayed_curriculum' and audit['empty_startup_verified']
state=a.unpack(read(root/'out'/'checkpoint.json')['state']);cat=CU.choice_catalogue(a,state.args[4]);_,entries=CL.verify_catalogue(a,m,cat,64)
history=state.args[3].args;proofs=[];branches=[];counts=collections.defaultdict(collections.Counter);revised=[];uses=[];observations=[];raw_offers={};debt_index={};receipts=[];raw_debts={}
baseline={}
if root.name=='cp41-exposed':
 baseline={(x['claim_ordinal'],x['mode']):x for x in read(root.parent/'cp40-exposed'/'SUMMARY.json')['branches']}
 refs=[True,True,True,True,True,True,False]
else:refs=read(root/'references.json')['truth']
for report,raw in zip(audit['reports'],history):
 row=dict(report);i=row['claim_ordinal']
 if i is not None:
  row.update(claim=data['tasks'][i]['mission']['term'],truth=refs[i])
  if row['outcome']=='certified':
   q=raw.args[0].args[1];p=raw.args[2];assert refs[i] and C.replay(a,m,q,p)
   row['witness_B']=O.show(p.args[2]);proofs.append(dict(branch=row['branch'],task=a.pack(q),certificate=a.pack(p)))
 else:row['claim']='endogenous practice task'
 prior=baseline.get((i,row['mode']))
 if prior:row.update(cp40_outcome=prior['outcome'],cp40_paid=prior['total_branch_paid'],cp40_offers=prior['telemetry'].get('composition_offers',0))
 branches.append(row)
keys=(b'construction_revision_',b'construction_composition_proposed',b'construction_composition_used',b'"status":"task_checked_result"',b'"status":"task_bounded_unresolved"',b'"status":"worklet_bounded_failure"')
for l in (root/'out'/'events.jsonl').open('rb'):
 if not any(k in l for k in keys):continue
 z=json.loads(l);e=z['event']
 if e['status']!='curriculum_engine_event':continue
 b=e['branch'];v=e['event'];s=v['status'];idx=z['index'];h=z['hash']
 if s.startswith('construction_revision_'):
  counts[b][s]+=1
  if s=='construction_revision_generated':
   obs=a.unpack(v['evidence']);o=obs.args[0];assert CO.verify_observation(a,m,obs,o.args[0],o.args[2]) is o
   observations.append(dict(branch=b,index=idx,hash=h,plans=v['plans'],blocked_debt_B=O.show(o.args[7].args[2].args[obs.args[1].atom]),checked_prefix=len(obs.args[2].args),evidence=v['evidence']))
 elif s=='construction_composition_proposed':
  counts[b][s]+=1
  o=a.unpack(v['offer']);i=o.args[4]
  if i.op=='compose/revised-index':
   t,d,origins,plan,_,receipt,key,edge=o.args
   assert all(x in entries for x in origins.args)
   CO.origin_plan(a,m,t,d,origins,plan,i)
   value=CO.checked_service(a,m,receipt,plan.args[1],CO.portable_service(a,m,receipt))
   assert edge.args[1] is a.seq(value) and C.checked_premises(a,m,t,edge.args[0].atom,edge.args[1].args)==edge.args[2].args
   item=dict(branch=b,index=idx,hash=h,revision_ordinal=i.args[1].atom,worklet=key.args[0].atom,witness_B=O.show(value),source_paths=[O.show(x.args[0]) for x in d.args[1].args],debts=[dict(task_B=O.show(q),status='not-checked-in-following-log') for q in edge.args[2].args])
   revised.append(item);raw_offers[idx]=v['offer']
   for j,q in enumerate(edge.args[2].args):debt_index.setdefault((b,q),[]).append((item,j))
 elif s=='construction_composition_used':
  counts[b][s]+=1;u=a.unpack(v['evidence']);t,code,p=CO.use_parts(a,m,u,entries)
  assert p is history[b].args[2]
  uses.append(dict(branch=b,index=idx,hash=h,revised=u.args[0].args[4].op=='compose/revised-index',evidence=v['evidence']))
 elif s in ('task_checked_result','task_bounded_unresolved'):
  # Only inspect proof tasks for actual checked debt outcomes.
  if 'task' not in v:continue
  q=a.unpack(v['task']);matches=debt_index.get((b,q))
  if not matches:continue
  if s=='task_checked_result':
   rr=a.unpack(v['result']);assert rr.args[0] is q and C.replay(a,m,q,rr.args[2])
   raw_debts[idx]=v['result']
  for item,j in matches:
   status='checked' if s=='task_checked_result' else 'bounded'
   if item['debts'][j]['status']=='checked':continue
   item['debts'][j].update(status=status,event_index=idx,event_hash=h)
for row in branches:
 b=row['branch'];row['observed_events']=dict(counts[b]);row['revised_offers']=sum(x['branch']==b for x in revised);row['revised_uses']=sum(x['branch']==b and x['revised'] for x in uses)
# Preserve one exact notable receipt per branch and all revised offers with a
# checked downstream debt; the complete raw log is separate.
chosen={}
for item in revised:
 if item['branch'] not in chosen or any(x['status']=='checked' for x in item['debts']):chosen[item['branch']]=item
selected=list(chosen.values())
if root.name=='cp41-exposed':
 notable=next(x for x in revised if x['branch']==7 and x['witness_B']=='term/div(term/sub(term/const(331), term/const(8)), term/const(17))')
 assert notable['debts'][0]['status']=='checked' and notable['debts'][1]['status']!='checked'
 if notable not in selected:selected.append(notable)
else:notable=None
for item in selected:
 receipts.append(dict(offer=raw_offers[item['index']],summary=item,checked_debts=[dict(index=x['event_index'],result=raw_debts[x['event_index']]) for x in item['debts'] if x['status']=='checked']))
save(root/'SUMMARY.json',dict(schema='cp41-exposed-summary-1',source_sha256=r['identity']['source'],exposed_engineering_only=True,formal_independent_discovery=False,initial_libraries_empty_verified=True,all_certificates_replayed=True,certificate_count=len(proofs),paid=r['paid'],comparison=r['comparison'],preferred=r['preferred'],log_hash=r['log_hash'],log_events=r['log_events'],construction_definitions=len(entries),programs=r['programs'],grammar=r['grammar'],revision_observations=len(observations),revised_offer_count=len(revised),revised_use_count=sum(x['revised'] for x in uses),composition_use_count=len(uses),branches=branches,revised_offers=revised,notable=notable,external_replay_paid=audit['external_replay_paid'],compact_replay_paid=m.paid))
save(root/'PROOF_ARCHIVE.json',dict(schema='cp41-compact-proof-archive-1',source_sha256=r['identity']['source'],construction_catalogue=a.pack(cat),proofs=proofs,revision_observations=observations,selected_revised_offers=receipts,composition_uses=uses))
save(root/'ARTIFACT_HASHES.json',dict(original_raw_artifacts={p.relative_to(root).as_posix():digest(p) for p in (root/'out').rglob('*') if p.is_file()},notes='Raw data retained in current workspace, not mirrored into Git. Hashes are not the raw logs.'))
print(root.name,len(proofs),'certificates',len(observations),'observations',len(revised),'revised offers',sum(x['revised'] for x in uses),'revised uses',flush=True)
