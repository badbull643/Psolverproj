"""Offline replay and retrospective witness-stop diagnostic. No model inference."""
import argparse, collections, hashlib, itertools, json, pathlib, sys
P=argparse.ArgumentParser();P.add_argument('--data',type=pathlib.Path,default=pathlib.Path('/mnt/data'));P.add_argument('--engine',type=pathlib.Path,default=pathlib.Path('/mnt/data/argument_v4'));P.add_argument('--out',type=pathlib.Path,default=pathlib.Path(__file__).parent/'analysis.json');a=P.parse_args();sys.path.insert(0,str(a.engine));import v4,proof
read=lambda name:json.loads((a.data/name).read_text())
r=[json.loads(l) for l in (a.data/'v4_local_generations.jsonl').read_text().splitlines()];s=read('v4_local_solver.json');m=read('v4_local_manifest.json');pr=v4.protocol();ts={t['id']:t for t in pr['tasks']};assert len(r)==len(pr['schedule']);v4.validate_saved(r,pr);assert v4.summarize(r)==read('v4_local_summary.json');assert v4.summarize(s['planner_runs'])==s['planner_summary']
for k,f in [('runner_sha256','v4.py'),('proof_sha256','proof.py'),('protocol_sha256','protocol.json')]:assert hashlib.sha256((a.engine/f).read_bytes()).hexdigest()==m[k]
assert m['gguf_sha256']==pr['expected_gguf']
refs={t:proof.direct(v) for t,v in ts.items()}
for x in s['direct']:assert all(x[k]==v for k,v in refs[x['task']].items())
# Replay planner selection as well as mathematical proofs.
for x in s['planner_runs']:
 q=v4.run_one(ts[x['task']],x['arm'],x['seed'],pr['budget'],weight=pr['heuristic_weight'])
 for k in ('plan','trace','events','verdict','noops','zero_gain','gain'):assert json.loads(json.dumps(q[k]))==x[k]

def witness(st):
 # Existential witness does not require every candidate to satisfy links.
 if not all(c is not None for c in st.exact):return None
 d,e=(l[2] for l in st.t['links'])
 for x in sorted(st.dom[0]):
  if x+d in st.dom[1] and x+d+e in st.dom[2]:
   w=[proof.construct(s,c,v) for s,c,v in zip(st.t['stations'],st.exact,[x,x+d,x+d+e])];assert proof.verify_witness(st.t,w);return w
 return None
rows=[]
for x in r+s['planner_runs']:
 t=ts[x['task']];assert proof.replay(t,x['events'],x['verdict']);status=x['verdict']['status'];assert status=='unknown' or (status=='possible')==bool(refs[x['task']]['solutions']);st=proof.State(t);early=None
 for i,e in enumerate(x['events'],1):
  assert st.step(e['action'])==e
  w=witness(st)
  if w is not None and early is None:early={'step':i,'witness':w}
  if w is not None:assert refs[x['task']]['solutions']
 rows.append(dict(task=x['task'],arm=x['arm'],seed=x['seed'],status=status,plan=x['plan'],executed=len(x['events']),noops=x['noops'],zero_gain=x['zero_gain'],wall_ns=x['wall_ns'],engine_ns=x['engine_ns'],model_queries=x['model_queries'],early_witness=early,final_domains=st.snapshot(),exact=[c is not None for c in st.exact]))
agg={}
for arm in 'ABCDSHU':
 z=[x for x in rows if x['arm']==arm];agg[arm]={'runs':len(z),'original_solved':sum(x['status']!='unknown' for x in z),'witness_stop_solved':sum(x['status']!='unknown' or x['early_witness'] is not None for x in z),'rescued':sum(x['status']=='unknown' and x['early_witness'] is not None for x in z),'executed_saved_on_positive':sum(x['executed']-x['early_witness']['step'] for x in z if x['status']=='possible' and x['early_witness'])}
# Inspect probability mass over redundant choices using the eight-token distribution, before masking.
import math
mass={}
for arm in 'CD':
 vals=[];overrides=0
 for x in r:
  if x['arm']!=arm:continue
  for tr in x['trace']:
   z=tr['logits'];
   if z is None:continue
   w=[math.exp(v-max(z)) for v in z];excluded={int(k) for k in tr['excluded']};vals.append(sum(w[i] for i in excluded)/sum(w));overrides+=max(range(8),key=lambda i:z[i]) in excluded
 mass[arm]={'queries':len(vals),'mean_raw_redundant_probability':sum(vals)/len(vals),'argmax_excluded':overrides}
result={'manifest':m,'model_summary':v4.summarize(r),'planner_summary':s['planner_summary'],'direct':s['direct'],'verified_runs':len(rows),'decisive_verified':sum(x['status']!='unknown' for x in rows),'model_trace_events':sum(len(x['events']) for x in r),'model_local_certificates':sum(e['certificate'] is not None for x in r for e in x['events']),'posthoc_witness_stop':agg,'raw_redundant_mass':mass,'rows':rows,'input_sha256':{n:hashlib.sha256((a.data/n).read_bytes()).hexdigest() for n in ['v4_local_generations.jsonl','v4_local_summary.json','v4_local_solver.json','v4_local_manifest.json']}}
a.out.write_text(json.dumps(result,indent=2));print(json.dumps({k:result[k] for k in ('verified_runs','decisive_verified','posthoc_witness_stop','raw_redundant_mass')},indent=2))
