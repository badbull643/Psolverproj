"""Post-run external engineering summary. Never mounted in candidate."""
import collections,hashlib,json,sys,time
from pathlib import Path
root=Path(sys.argv[1]).resolve();sys.path.insert(0,str(root/'stage'/'source'))
from psolve import base_objects as O,completion_tasks as CT,completion_feedback as CF,completion_population as PF,construction_composition as CO,construction_learning as CL,curriculum as CU,scoped_proof as C,worker,residual_unified as U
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
baseline={tag:{(x['claim_ordinal'],x['mode']):x for x in read(root.parent/(tag+'-exposed')/'SUMMARY.json')['branches']} for tag in ('cp40','cp41','cp42','cp43')}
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
keys=(b'"status":"task_checked_result"',b'"status":"task_completion_checked"',b'"status":"population_',b'"status":"task_opened"',b'"status":"task_abandoned_unneeded"',b'"status":"task_bounded_unresolved"',b'"status":"task_reopened"')
last=None;memo={};arena=None;meter=None;origins=set();launches=set();opened={};unresolved={}
for l in (root/'out'/'events.jsonl').open('rb'):
 if not any(k in l for k in keys):continue
 z=json.loads(l);e=z['event']
 if e['status']!='curriculum_engine_event':continue
 b=e['branch'];v=e['event'];s=v['status'];idx=z['index'];h=z['hash']
 if b!=last:
  last=b;memo={};arena=O.Arena();meter=U.Meter(160_000_000,time.monotonic()+180);origins=set();launches=set();opened={};unresolved={}
 A=arena;M=meter
 def decode(k):return A.unpack(v[k])
 if s in ('task_opened','task_abandoned_unneeded','task_bounded_unresolved','task_reopened'):
  q=decode('task')
  if s=='task_bounded_unresolved':unresolved[q]=v.get('reason')
  elif s=='task_reopened':unresolved.pop(q,None)
  if q in opened:counts[b]['revised_'+opened[q]+'_'+s]+=1
  continue
 if s=='task_checked_result':
  q=decode('task');rr=decode('result');assert rr.args[0] is q;memo[q]=rr;unresolved.pop(q,None);continue
 if s=='task_completion_checked':
  rr=decode('result');q=decode('task');p=CT.checked(A,M,q,rr,memo);assert p.args[2].atom==v['outcome'];counts[b][s+'_'+v['outcome']]+=1;continue
 if not s.startswith('population_'):continue
 counts[b][s]+=1
 if s=='population_origin_observed':
  o=decode('origin');t,edge,k,q=o.args
  assert CF.origin(A,M,t,edge,k.atom,memo) is o
  assert edge.args[2].args[k.atom] in unresolved
  origins.add(o)
 elif s=='population_profile_checked':
  q=decode('task');rr=decode('result')
  assert memo[q] is rr and PF.compute(A,M,q,memo) is rr.args[2] and PF.binding(A,q,rr.args[2]) is rr.args[1]
 elif s=='population_comparison_used':
  batch=decode('batch');rr=decode('result');q=rr.args[0]
  assert memo[q] is rr and all(o in origins for o in batch.args) and q.args[1].args==tuple(memo[o.args[3]] for o in batch.args)
  counts[b]['compared_routes']+=len(batch.args)
 elif s=='population_revision_launched':
  l0=decode('launch');o,record,proposal,q=l0.args
  assert o in origins and PF.revised(A,M,o,record,proposal,memo) is q
  launches.add(l0);opened[q]='completion';counts[b]['proposal_'+proposal.args[3].atom]+=1
 elif s=='population_revision_checked':
  l0,rr,p=decode('launch'),decode('receipt'),decode('proof')
  assert l0 in launches and CF.close(A,M,l0.args[0],rr,memo) is p
  opened[CF.demand(A,l0.args[0].args[0],l0.args[3])]='synthesis'
 elif s=='population_executor_acquired':
  l0,rr,d,rs=decode('launch'),decode('receipt'),decode('definition'),decode('synthesis')
  assert l0 in launches and CF.acquired(A,CF.demand(A,l0.args[0].args[0],l0.args[3]),rs,memo)==(d,rr)
 elif s=='population_original_checked':
  o,rr=decode('origin'),decode('receipt');assert o in origins;CF.close(A,M,o,rr,memo)
 elif s=='population_constructor_revision':
  batch,record,obs=decode('batch'),decode('result'),decode('observation')
  assert all(o in origins for o in batch.args) and memo[record.args[0]] is record
  assert any(o.args[1] is obs.args[0].args[7] for o in batch.args)
  CO.verify_observation(A,M,obs,obs.args[0].args[0],obs.args[0].args[2])
 elif s=='population_revision_bounded':
  l0=decode('launch');assert l0 in launches
  if v['reason']=='solved':assert CT.checked(A,M,l0.args[3],memo[l0.args[3]],memo).args[2] is A.symbol('bounded')
 elif s=='population_executor_bounded':
  assert decode('launch') in launches
 else:raise AssertionError(s)
 key=(b,s)
 if key not in samples:samples[key]=dict(branch=b,index=idx,hash=h,event=v)
for row in branches:row['population_events']=dict(counts[row['branch']])
summary=dict(schema='cp44-exposed-summary-1',source_sha256=r['identity']['source'],proofs_replayed=len(proofs),empty_startup_verified=audit['empty_startup_verified'],paid=audit['paid'],training_recipes=len(entries),branches=branches,event_counts=dict(sum((c for c in counts.values()),collections.Counter())))
save(root/'SUMMARY.json',summary)
chosen=set()
for outcome in ('certified','bounded'):
 for row in branches:
  if row['outcome']==outcome and counts[row['branch']]['population_comparison_used']:
   chosen.add(row['branch']);break
save(root/'PROOF_ARCHIVE.json',dict(proofs=proofs,feedback_sample_index=[{k:x[k] for k in ('branch','index','hash')}|{'status':x['event']['status']} for x in samples.values()],feedback_samples=[x for x in samples.values() if x['branch'] in chosen],catalogue=a.pack(cat),limitation='Representative exact B payloads and event identities. Independent profile and proposal binding recomputed using logged checked receipts. Bounded outcomes are not false propositions. Raw local chain separately hashed.'))
save(root/'ARTIFACT_HASHES.json',{str(p.relative_to(root)):digest(p) for p in [root/'out'/'events.jsonl',root/'out'/'checkpoint.json',root/'out'/'result.json',root/'input.json',root/'config.json',root/'replay.json',root/'SUMMARY.json',root/'PROOF_ARCHIVE.json']})
print(json.dumps({k:v for k,v in summary.items() if k!='branches'},indent=2))
for row in branches:print(row['branch'],row['claim_ordinal'],row['mode'],row['outcome'],row['total_branch_paid'],row['population_events'])
