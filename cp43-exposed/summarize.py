"""External CP43 engineering evidence analysis; not mounted in candidate."""
import collections,hashlib,json,sys,time
from pathlib import Path
root=Path(sys.argv[1]).resolve();sys.path.insert(0,str(root/'stage'/'source'))
from psolve import base_objects as O,completion_tasks as CT,completion_feedback as CF,construction_composition as CO,construction_learning as CL,curriculum as CU,scoped_proof as C,worker,residual_unified as U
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
baseline={tag:{(x['claim_ordinal'],x['mode']):x for x in read(root.parent/(tag+'-exposed')/'SUMMARY.json')['branches']} for tag in ('cp40','cp41','cp42')}
refs=[True,True,True,True,True,True,False]
for report,raw in zip(audit['reports'],history):
 row=dict(report);i=row['claim_ordinal']
 if i is not None:
  row.update(claim=data['tasks'][i]['mission']['term'],truth=refs[i])
  if row['outcome']=='certified':
   q=raw.args[0].args[1];p=raw.args[2];assert refs[i] and C.replay(a,m,q,p)
   proofs.append(dict(branch=row['branch'],task=a.pack(q),certificate=a.pack(p)))
 else:row['claim']='endogenous practice task'
 for tag,prev in baseline.items():
  p=prev.get((i,row['mode']))
  if p:row[tag+'_outcome']=p['outcome'];row[tag+'_paid']=p['total_branch_paid']
 branches.append(row)
keys=(b'"status":"task_checked_result"',b'"status":"task_completion_checked"',b'"status":"completion_feedback_')
last=None;memo={};arena=None;meter=None;observations={};revision_tasks={}
keys=keys+(b'task_opened',b'task_abandoned_unneeded')
for l in (root/'out'/'events.jsonl').open('rb'):
 if not any(k in l for k in keys):continue
 z=json.loads(l);e=z['event']
 if e['status']!='curriculum_engine_event':continue
 b=e['branch'];v=e['event'];s=v['status'];idx=z['index'];h=z['hash']
 if b!=last:
  last=b;memo={};arena=O.Arena();meter=U.Meter(160_000_000,time.monotonic()+180);observations={};revision_tasks={}
 A=arena;M=meter
 def decode(k):return A.unpack(v[k])
 if s in ('task_opened','task_abandoned_unneeded'):
  q=decode('task')
  if q in revision_tasks:counts[b]['revised_'+revision_tasks[q]+'_'+s]+=1
  continue
 if s=='task_checked_result':
  q=decode('task');rr=decode('result');assert rr.args[0] is q;memo[q]=rr;continue
 if s=='task_completion_checked':
  rr=decode('result');q=decode('task');p=CT.checked(A,M,q,rr,memo);assert p.args[2].atom==v['outcome'];counts[b][s+'_'+v['outcome']]+=1;continue
 if not s.startswith('completion_feedback_'):continue
 counts[b][s]+=1
 if s=='completion_feedback_generated':
  o=decode('origin');t,edge,k,q=o.args
  assert CF.origin(A,M,t,edge,k.atom,memo) is o
  observations[o]=None
 elif s=='completion_feedback_profile_checked':
  q=decode('task');rr=decode('result')
  assert memo[q] is rr and CF.compute(A,M,q,memo) is rr.args[2] and CF.binding(A,q,rr.args[2]) is rr.args[1]
  counts[b][q.op]+=1
 elif s=='completion_feedback_revision':
  o,source,info,rep,q,d=(decode(k) for k in ('origin','source','information','representation','request','synthesis'))
  assert o in observations and q in CF.alternatives(A,M,o,source,info,rep,memo) and CF.demand(A,o.args[0],q) is d
  observations[o]=(source,info,rep,q,d);revision_tasks[q]='completion';revision_tasks[d]='synthesis'
 elif s=='completion_feedback_proof_checked':
  o,rr,d,rs,proof=(decode(k) for k in ('origin','receipt','definition','synthesis','proof'))
  assert o in observations and observations[o] is not None
  assert CF.acquired(A,observations[o][-1],rs,memo)==(d,rr) and CF.close(A,M,o,rr,memo) is proof
 elif s=='completion_feedback_original_checked':
  o,rr=decode('origin'),decode('receipt');assert o in observations;CF.close(A,M,o,rr,memo)
 elif s=='completion_feedback_constructor_revision':
  o,info,rep,obs=(decode(k) for k in ('origin','information','representation','observation'))
  assert o in observations and obs.args[0].args[7] is o.args[1]
  CO.verify_observation(A,M,obs,o.args[0],obs.args[0].args[2])
  assert memo[info.args[0]] is info and memo[rep.args[0]] is rep
 elif s=='completion_feedback_revision_bounded':
  o,q=decode('origin'),decode('request');assert o in observations
 else:raise AssertionError(s)
 key=(b,s)
 if s=='completion_feedback_profile_checked':key=(b,s,q.op)
 if key not in samples:
  samples[key]=dict(branch=b,index=idx,hash=h,event=v)
for row in branches:row['feedback_events']=dict(counts[row['branch']])
summary=dict(schema='cp43-exposed-summary-1',source_sha256=r['identity']['source'],proofs_replayed=len(proofs),empty_startup_verified=audit['empty_startup_verified'],paid=audit['paid'],training_recipes=len(entries),branches=branches,event_counts=dict(sum((c for c in counts.values()),collections.Counter())))
save(root/'SUMMARY.json',summary)
# Keep all root certificates and compact event identities; retain full
# representative B payloads from one certified and one bounded branch.
chosen=set()
for outcome in ('certified','bounded'):
 for row in branches:
  if row['outcome']==outcome and counts[row['branch']]['completion_feedback_generated']:
   chosen.add(row['branch']);break
save(root/'PROOF_ARCHIVE.json',dict(proofs=proofs,feedback_sample_index=[{k:x[k] for k in ('branch','index','hash')}|{'status':x['event']['status']} for x in samples.values()],feedback_samples=[x for x in samples.values() if x['branch'] in chosen],catalogue=a.pack(cat),limitation='Samples linked to local raw chain. Structural profile and revision binding independently reconstructed from earlier checked task receipts. Bound observations are not mathematical impossibility proofs.'))
save(root/'ARTIFACT_HASHES.json',{str(p.relative_to(root)):digest(p) for p in [root/'out'/'events.jsonl',root/'out'/'checkpoint.json',root/'out'/'result.json',root/'input.json',root/'config.json',root/'replay.json',root/'SUMMARY.json',root/'PROOF_ARCHIVE.json']})
print(json.dumps({k:v for k,v in summary.items() if k!='branches'},indent=2))
for row in branches:print(row['branch'],row['claim_ordinal'],row['mode'],row['outcome'],row['total_branch_paid'],row['feedback_events'])
