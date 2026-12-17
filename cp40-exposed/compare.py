"""External post-run evidence extraction; never part of the candidate."""
import collections, hashlib, json, sys, time
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'stage'/'source'))
from psolve import base_objects as O, curriculum as CU, construction_learning as CL, construction_composition as CO, scoped_proof as C, worker, residual_unified as U
def read(p): return json.loads(p.read_bytes())
def save(p,x): p.write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as fp:
  for b in iter(lambda:fp.read(1024*1024),b''):h.update(b)
 return dict(sha256=h.hexdigest(),bytes=p.stat().st_size)
a=O.Arena();m=U.Meter(160_000_000,time.monotonic()+120)
baseline=read(root.parent/'cp39-exploratory'/'SUMMARY.json')['curriculum']
old={(x['claim_ordinal'],x['mode']):x for x in baseline['branches']}
r=read(root/'out'/'result.json');audit=read(root/'replay.json')
assert audit['status']=='replayed_curriculum' and audit['empty_startup_verified'] and audit['checkpoint_terminal']
assert worker.source_hash()==r['identity']['source']
state=a.unpack(read(root/'out'/'checkpoint.json')['state'])
cat=CU.choice_catalogue(a,state.args[4]);examples,entries=CL.verify_catalogue(a,m,cat,64)
history=state.args[3].args
branches=[];proofs=[];observed=collections.defaultdict(collections.Counter);trace=collections.defaultdict(list);uses=[];first_wait={}
for report,raw in zip(audit['reports'],history):
 row=dict(report);prior=old[(row['claim_ordinal'],row['mode'])]
 row.update(claim=prior['claim'],cp39_paid=prior['total_branch_paid'],cp39_outcome=prior['outcome'],cp39_offers=prior['telemetry'].get('composition_offers',0),cp39_uses=prior['telemetry'].get('composition_uses',0))
 if 'truth' in prior:row['truth']=prior['truth']
 if row['outcome']=='certified':
  q=raw.args[0].args[1];cert=raw.args[2];assert prior['truth'] and C.replay(a,m,q,cert)
  row['witness_B']=O.show(cert.args[2]);proofs.append(dict(branch=row['branch'],task=a.pack(q),certificate=a.pack(cert)))
 branches.append(row)
keys=(b'construction_composition_',b'direct_typed_request_dispatched',b'worklet_checked_return_dispatched',b'"lane":"compose"')
with (root/'out'/'events.jsonl').open('rb') as stream:
 for raw in stream:
  if not any(k in raw for k in keys):continue
  row=json.loads(raw);e=row['event']
  if e['status']!='curriculum_engine_event':continue
  b=e['branch'];v=e['event'];s=v['status']
  observed[b][s]+=1
  if v.get('lane')=='compose':
   event={k:x for k,x in v.items() if k not in ('task','dependency')}
   if 'dependency' in v:event['dependency_op']=a.unpack(v['dependency']).op
   if s=='worklet_suspended':first_wait.setdefault(b,event['dependency_op'])
   trace[b].append(dict(index=row['index'],hash=row['hash'],event=event))
  if s=='construction_composition_used':
   u=a.unpack(v['evidence']);q,code,p=CO.use_parts(a,m,u,entries)
   assert q is history[b].args[0].args[1] and p is history[b].args[2]
   uses.append(dict(branch=b,index=row['index'],hash=row['hash'],evidence=v['evidence'],code_B=O.show(code),witness_B=O.show(p.args[2]),origins=len(u.args[0].args[2].args),calls=len(u.args[0].args[3].args[3].args)))
for row in branches:
 b=row['branch'];row['observed_events']=dict(observed[b]);row['first_composition_wait']=first_wait.get(b)
assert len(uses)==sum(x['telemetry'].get('composition_uses',0) for x in branches)==1
assert all(v=='task/service' for v in first_wait.values())
save(root/'SUMMARY.json',dict(schema='cp40-exposed-comparison-1',source_sha256=r['identity']['source'],baseline_source_sha256=read(root.parent/'cp39-exploratory'/'SUMMARY.json')['source_sha256'],exposed_engineering_only=True,formal_independent_discovery=False,initial_libraries_empty_verified=True,all_certificates_replayed=True,certificate_count=len(proofs),wrong_certificates=0,paid=r['paid'],cp39_paid=baseline['paid'],preferred=r['preferred'],comparison=r['comparison'],cp39_comparison=baseline['comparison'],log_hash=r['log_hash'],log_events=r['log_events'],construction_definitions=len(entries),construction_examples=len(examples),programs=r['programs'],grammar=r['grammar'],recursive_programs=r['recursive_programs'],composition_uses=[{k:v for k,v in x.items() if k!='evidence'} for x in uses],branches=branches,external_replay_paid=audit['external_replay_paid'],compact_replay_paid=m.paid))
save(root/'PROOF_ARCHIVE.json',dict(schema='cp40-compact-proof-archive-1',source_sha256=r['identity']['source'],construction_catalogue=a.pack(cat),proofs=proofs,composition_uses=uses,composition_worklet_trace=trace))
save(root/'ARTIFACT_HASHES.json',dict(original_raw_artifacts={p.relative_to(root).as_posix():digest(p) for p in (root/'out').rglob('*') if p.is_file()},notes='Raw logs retained in current workspace, not mirrored in Git. Two interrupted development runs are not counted as final evidence.'))
print('Verified composition uses:',[{k:v for k,v in x.items() if k!='evidence'} for x in uses])
