"""External evidence summary, never mounted in the candidate."""
import collections,hashlib,json,sys,time
from pathlib import Path
root=Path(sys.argv[1]).resolve();sys.path.insert(0,str(root/'stage'/'source'))
from psolve import base_objects as O,completion_tasks as CT,construction_learning as CL,curriculum as CU,scoped_proof as C,worker,residual_unified as U
def read(p):return json.loads(p.read_bytes())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,separators=(',',':'))+'\n')
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
 return dict(sha256=h.hexdigest(),bytes=p.stat().st_size)
r=read(root/'out'/'result.json');audit=read(root/'replay.json');data=read(root/'input.json')
assert worker.source_hash()==r['identity']['source'] and audit['status']=='replayed_curriculum' and audit['empty_startup_verified']
a=O.Arena();m=U.Meter(160_000_000,time.monotonic()+180)
state=a.unpack(read(root/'out'/'checkpoint.json')['state']);cat=CU.choice_catalogue(a,state.args[4]);_,entries=CL.verify_catalogue(a,m,cat,64)
history=state.args[3].args;proofs=[];branches=[];counts=collections.defaultdict(collections.Counter);samples={}
baseline={(x['claim_ordinal'],x['mode']):x for x in read(root.parent/'cp41-exposed'/'SUMMARY.json')['branches']}
baseline40={(x['claim_ordinal'],x['mode']):x for x in read(root.parent/'cp40-exposed'/'SUMMARY.json')['branches']}
refs=[True,True,True,True,True,True,False]
for report,raw in zip(audit['reports'],history):
 row=dict(report);i=row['claim_ordinal']
 if i is not None:
  row.update(claim=data['tasks'][i]['mission']['term'],truth=refs[i])
  if row['outcome']=='certified':
   q=raw.args[0].args[1];p=raw.args[2];assert refs[i] and C.replay(a,m,q,p)
   row['witness_B']=O.show(p.args[2]);proofs.append(dict(branch=row['branch'],task=a.pack(q),certificate=a.pack(p)))
 else:row['claim']='endogenous practice task'
 for tag,prior in [('cp41',baseline),('cp40',baseline40)]:
  p=prior.get((i,row['mode']))
  if p:row[tag+'_outcome']=p['outcome'];row[tag+'_paid']=p['total_branch_paid']
 branches.append(row)
# Reconstruct per-branch checked memo from prior logged task_checked_result
# events; verify actual completion receipt binding, not truth of a bounded label.
keys=(b'"status":"task_checked_result"',b'"status":"task_completion_checked"',b'"status":"completion_proof_route_used"',b'"status":"construction_composition_used"')
last=None;memo={};arena=None;meter=None
for l in (root/'out'/'events.jsonl').open('rb'):
 if not any(k in l for k in keys):continue
 z=json.loads(l);e=z['event']
 if e['status']!='curriculum_engine_event':continue
 b=e['branch'];v=e['event'];s=v['status'];idx=z['index'];h=z['hash']
 if b!=last:
  last=b;memo={};arena=O.Arena();meter=U.Meter(160_000_000,time.monotonic()+180)
 if s=='task_checked_result':
  q=arena.unpack(v['task']);rr=arena.unpack(v['result']);assert rr.args[0] is q
  memo[q]=rr
 elif s in ('task_completion_checked','completion_proof_route_used'):
  rr=arena.unpack(v['result'] if s=='task_completion_checked' else v['progress']);q=rr.args[0]
  p=CT.checked(arena,meter,q,rr,memo);status=p.args[2].atom
  counts[b][s+'_'+status]+=1
  if s=='task_completion_checked':
   assert status==v['outcome'] and len(p.args[1].args)==v['checked_prefix']
  else:assert status=='complete' and q.args[0] is arena.unpack(v['task'])
  key=(b,s,status)
  if key not in samples:
   samples[key]=dict(branch=b,index=idx,hash=h,status=s,outcome=status,checked_prefix=len(p.args[1].args),receipt=arena.pack(rr))
 elif s=='construction_composition_used':
  counts[b][s]+=1
for row in branches:row['completion_events']=dict(counts[row['branch']])
summary=dict(schema='cp42-exposed-summary-1',source_sha256=r['identity']['source'],proofs_replayed=len(proofs),empty_startup_verified=audit['empty_startup_verified'],paid=audit['paid'],training_recipes=len(entries),branches=branches,event_counts=dict(sum((c for c in counts.values()),collections.Counter())))
save(root/'SUMMARY.json',summary)
save(root/'PROOF_ARCHIVE.json',dict(proofs=proofs,completion_samples=list(samples.values()),catalogue=a.pack(cat),limitation='Samples retain exact B receipts and links to raw chain. Memo reconstruction validates recorded completion binding, not mathematical falsity of a bounded label. Root certificates independently replayed.'))
save(root/'ARTIFACT_HASHES.json',{str(p.relative_to(root)):digest(p) for p in [root/'out'/'events.jsonl',root/'out'/'checkpoint.json',root/'out'/'result.json',root/'input.json',root/'config.json',root/'replay.json',root/'SUMMARY.json',root/'PROOF_ARCHIVE.json']})
print(json.dumps({k:v for k,v in summary.items() if k!='branches'},indent=2))
for row in branches:print(row['branch'],row['claim_ordinal'],row['mode'],row['outcome'],row['total_branch_paid'],row['completion_events'])
