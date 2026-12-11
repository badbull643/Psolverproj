"""Argument V4: direct single-token proof-operation selection, verified persistent state."""
import argparse,hashlib,json,math,os,random,sys,time
from pathlib import Path
from proof import State,direct,replay
from v3_reference import locate,sha
ROOT=Path(__file__).resolve().parent

def protocol():
 p=ROOT/'protocol.json'
 if sha(p)!=(ROOT/'PROTOCOL.sha256').read_text().split()[0]:raise RuntimeError('Protocol mismatch')
 return json.loads(p.read_text())

def prompt(t,blind):
 a=['<|im_start|>system\nYou are planning a mathematical proof. Select one action digit at each step. Your goal is to decide if all three station outputs can satisfy the two links.\n<|im_end|>\n<|im_start|>user\n']
 for i,s in enumerate(t['stations']):
  op='add any listed positive increment repeatedly' if s['kind']=='add' else 'XOR with any listed integer mask repeatedly (5 bits)'
  a.append(f'Station {chr(65+i)}: starts {s["start"]}; {op}: {s["moves"]}; output range [{s["lo"]},{s["hi"]}].\n')
 for i,j,d in t['links']:a.append(f'Link: output {chr(65+j)} = output {chr(65+i)} + ({d}).\n')
 a.append('Actions: 0,1,2 derive cheap conserved congruence or bit parity for A,B,C respectively. 3,4,5 derive exact local reachable outputs for A,B,C respectively. 6 propagate link AB; 7 propagate link BC. Propagation intersects domains in both directions. Local facts and domains persist. Empty domain proves impossible. To construct a witness, establish all three exact local facts and make both links consistent. You have at most eight action choices. Do not waste choices repeating facts or propagating unchanged links.\n')
 a.append('Plan all eight actions without feedback.\n' if blind else 'After each choice you will receive the resulting facts and remaining domains.\n')
 a.append('<|im_end|>\n<|im_start|>assistant\nAction: ')
 return ''.join(a)

def receipt(event):
 c=event['certificate'];info=''
 if c:
  if c['kind']=='gcd':info=f' g={c["g"]}'
  elif c['kind']=='parity':info=f' parity mask={c["mask"]}'
  elif c['kind']=='residue':info=f' mod {len(c["D"])} thresholds={c["D"]}'
  else:info=f' span={list(c["words"])}'
 return '\nResult: '+event['receipt']+info+'; domains A,B,C='+str(event['after'])+'\nAction: '

class Local:
 """Same raw llama.cpp API as successful V3; append-only chunks, no rollback needed."""
 def __init__(self,path,gpu,fresh=False):
  import llama_cpp
  self.lib=llama_cpp;self.fresh=fresh
  if gpu!=0 and hasattr(llama_cpp,'llama_supports_gpu_offload') and not llama_cpp.llama_supports_gpu_offload():raise RuntimeError('GPU backend unavailable')
  self.llm=llama_cpp.Llama(model_path=str(path),n_gpu_layers=gpu,n_ctx=2048,n_batch=256,logits_all=False,verbose=False)
  self.ids=[]
  for i in range(8):
   b=str(i).encode();z=self.llm.tokenize(b,add_bos=False,special=False)
   if len(z)!=1 or self.llm.detokenize(z)!=b:raise RuntimeError('Digit is not one exact token')
   self.ids.append(z[0])
  if len(set(self.ids))!=8:raise RuntimeError('Non-distinct tokens')
 def start(self,t,blind):
  self.chunks=[self.llm.tokenize(prompt(t,blind).encode(),add_bos=False,special=True)];self.done=0;self.forward=0;self.prefill=0;self.llm.reset()
 def append(self,a,text):
  # Tokenization of appended chunks is explicit; evaluated identical chunks in both modes.
  ids=[self.ids[a]]+self.llm.tokenize(text.encode(),add_bos=False,special=False)
  self.chunks.append(ids)
 def score(self):
  if sum(map(len,self.chunks))>=2048:raise RuntimeError('Context limit: no truncation allowed')
  if self.fresh:self.llm.reset();self.done=0
  while self.done<len(self.chunks):
   ids=self.chunks[self.done];self.llm.eval(ids);self.forward+=len(ids);self.prefill+=len(ids) if self.done==0 else 0;self.done+=1
  ptr=self.lib.llama_get_logits_ith(self.llm.ctx,-1)
  if not ptr:raise RuntimeError('No logits')
  z=[float(ptr[i]) for i in self.ids]
  if not all(math.isfinite(x) for x in z):raise RuntimeError('Nonfinite logits')
  return z

def check_backend(model,tasks):
 requested=model.fresh;worst=0.;maxctx=0
 try:
  for t in tasks:
   for blind in (True,False):
    model.fresh=requested;model.start(t,blind);st=State(t)
    for a in (None,3,4,6,5,7):
     if a is not None:model.append(a,'\nAction: ' if blind else receipt(st.step(a)))
     model.fresh=requested;z=model.score();model.fresh=True;q=model.score();model.fresh=requested
     worst=max(worst,max(abs(x-y) for x,y in zip(z,q)));maxctx=max(maxctx,sum(map(len,model.chunks)))
  print(f'Preflight: max absolute logit difference {worst:.6f}, limit 0.05; digit IDs {model.ids}; tested context {maxctx} tokens',flush=True)
  if worst>0.05:raise RuntimeError('Fresh replay inconsistent' if requested else 'Cache mismatch; try --fresh')
  print('Preflight OK:', 'fresh' if requested else 'stable-cache')
 finally:model.fresh=requested

class Toy:
 def __init__(self,mode):self.mode=mode
 def start(self,t,blind):self.forward=self.prefill=0;self.last=None
 def append(self,a,text):self.last=a
 def score(self):
  self.forward+=1
  if self.mode=='neutral':return [0.]*8
  # Simulated anchoring, not measured Qwen behavior.
  return [3.5 if i==(0 if self.last is None else self.last) else 0. for i in range(8)]

def pick(z,choices,rng):
 if len(choices)==1:return choices[0]
 m=max(z[a] for a in choices);w=[math.exp(z[a]-m) for a in choices];x=rng.random()*sum(w)
 for a,v in zip(choices,w):
  x-=v
  if x<0:return a
 return choices[-1]

def run_one(t,arm,seed,budget,backend=None,weight=1.5):
 rng=random.Random(seed);st=State(t);trace=[];plan=[];engine_ns=model_ns=0;queries=forced=0;start=time.perf_counter_ns()
 if backend:backend.start(t,arm=='A')
 verdict=st.verdict()
 for _ in range(budget):
  if arm!='A' and verdict['status']!='unknown':break
  tick=time.perf_counter_ns();eligible,excluded=st.eligible();choices=eligible if arm in ('C','D','S','U','H') else list(range(8));h={a:st.heuristic(a) for a in choices} if arm in ('D','S','H') else {};engine_ns+=time.perf_counter_ns()-tick
  if not choices:break
  raw=None;scores=None
  if arm=='S':a=max(choices,key=lambda a:(h[a],-a))
  elif arm=='U':a=rng.choice(choices)
  elif arm=='H':a=pick([weight*h.get(i,0) for i in range(8)],choices,rng)
  elif len(choices)==1:a=choices[0];forced+=1
  else:
   tick=time.perf_counter_ns();raw=backend.score();model_ns+=time.perf_counter_ns()-tick;queries+=1
   scores=[raw[a]+weight*h.get(a,0) for a in range(8)];a=pick(scores,choices,rng)
  plan.append(a);trace.append(dict(action=a,allowed=choices,excluded=excluded if arm in ('C','D','S','U','H') else {},logits=raw,scores=scores,heuristic=h))
  if arm=='A':backend.append(a,'\nAction: ');continue
  tick=time.perf_counter_ns();e=st.step(a);verdict=st.verdict();engine_ns+=time.perf_counter_ns()-tick
  if backend:backend.append(a,receipt(e))
 if arm=='A':
  tick=time.perf_counter_ns()
  for a in plan:
   if verdict['status']!='unknown':break
   st.step(a);verdict=st.verdict()
  engine_ns+=time.perf_counter_ns()-tick
 tick=time.perf_counter_ns();ok=replay(t,st.events,verdict);engine_ns+=time.perf_counter_ns()-tick
 if not ok:raise RuntimeError('Proof replay failed')
 return dict(task=t['id'],arm=arm,seed=seed,budget=budget,plan=plan,trace=trace,events=st.events,verdict=verdict,model_queries=queries,forced=forced,backend_eval_tokens=backend.forward if backend else 0,prompt_eval_tokens=backend.prefill if backend else 0,engine_ns=engine_ns,model_ns=model_ns,wall_ns=time.perf_counter_ns()-start,noops=sum(e['excluded'] is not None for e in st.events),zero_gain=sum(e['gain']==0 for e in st.events),gain=sum(e['gain'] for e in st.events))

def summarize(rows):
 out={}
 for r in rows:
  d=out.setdefault(r['arm'],dict(runs=0,decisive=0,possible=0,impossible=0,unknown=0,actions=0,executed=0,model_queries=0,forced=0,noops=0,zero_gain=0,gain=0,backend_eval_tokens=0,prompt_eval_tokens=0,engine_ns=0,model_ns=0,wall_ns=0));d['runs']+=1;k=r['verdict']['status'];d[k]+=1;d['decisive']+=k!='unknown';d['actions']+=len(r['plan']);d['executed']+=len(r['events'])
  for k in ('model_queries','forced','noops','zero_gain','gain','backend_eval_tokens','prompt_eval_tokens','engine_ns','model_ns','wall_ns'):d[k]+=r[k]
 return out

def solver(pr):
 rows=[];refs=[]
 for t in pr['tasks']:
  tick=time.perf_counter_ns();r=direct(t);r.update(task=t['id'],wall_ns=time.perf_counter_ns()-tick);refs.append(r)
  rows.append(run_one(t,'S',42000,pr['budget']))
  rows.append(run_one(t,'H',42000+int(t['id'][1:]),pr['budget'],weight=pr['heuristic_weight']))
  for s in range(20):rows.append(run_one(t,'U',s,pr['budget']))
  for row in rows:
   if row['task']==t['id'] and row['verdict']['status']!='unknown':assert (row['verdict']['status']=='possible')==bool(r['solutions'])
 return {'direct':refs,'planner_summary':summarize(rows),'planner_runs':rows}

def validate_saved(rows,pr):
 if len(rows)>len(pr['schedule']):raise RuntimeError('Too many run records')
 ts={t['id']:t for t in pr['tasks']}
 for r,s in zip(rows,pr['schedule']):
  if any(r[k]!=s[k] for k in ('task','arm','seed')) or r['budget']!=pr['budget'] or not replay(ts[r['task']],r['events'],r['verdict']):raise RuntimeError('Saved record mismatch')
  # Replay controller from logged logits, including the exclusions and sampling choices.
  class Recorded:
   def start(self,t,blind):self.forward=self.prefill=0;self.z=iter(x['logits'] for x in r['trace'] if x['logits'] is not None)
   def append(self,a,text):pass
   def score(self):return next(self.z)
  q=run_one(ts[r['task']],r['arm'],r['seed'],pr['budget'],Recorded(),pr['heuristic_weight'])
  # JSON round-trip normalises dict keys to strings.
  for k in ('plan','trace','events','verdict','model_queries','forced','noops','zero_gain','gain'):
   if json.loads(json.dumps(q[k]))!=r[k]:raise RuntimeError('Recorded trace mismatch: '+k)

def local_run(a,pr):
 path=Path(a.model) if a.model else locate();digest=sha(path)
 if digest!=pr['expected_gguf']:raise RuntimeError('Model fingerprint differs from V3; not the frozen Qwen experiment')
 model=Local(path,a.gpu_layers,a.fresh);check_backend(model,pr['tasks'][:2])
 if a.command=='preflight':return
 meta={'gguf_sha256':digest,'backend_version':model.lib.__version__,'evaluation_mode':'fresh' if a.fresh else 'stable-cache','gpu_layers_requested':a.gpu_layers,'protocol_sha256':sha(ROOT/'protocol.json'),'runner_sha256':sha(Path(__file__)),'proof_sha256':sha(ROOT/'proof.py'),'token_ids':model.ids,'python':sys.version,'platform':sys.platform}
 mf=ROOT/'v4_local_manifest.json';f=ROOT/'v4_local_generations.jsonl'
 if mf.exists():
  if json.loads(mf.read_text())!=meta:raise RuntimeError('Run configuration changed. Use new folder.')
 else:
  if f.exists():raise RuntimeError('Log without manifest')
  mf.write_text(json.dumps(meta,indent=2))
 rows=[json.loads(l) for l in f.read_text().splitlines()] if f.exists() else [];validate_saved(rows,pr);tasks={t['id']:t for t in pr['tasks']}
 for s in pr['schedule'][len(rows):]:
  r=run_one(tasks[s['task']],s['arm'],s['seed'],pr['budget'],model,pr['heuristic_weight'])
  with f.open('a',encoding='utf8') as h:h.write(json.dumps(r)+'\n');h.flush();os.fsync(h.fileno())
  rows.append(json.loads(json.dumps(r)));print(r['task'],r['arm'],r['verdict']['status'],len(r['plan']),'actions',r['model_queries'],'queries',flush=True)
  (ROOT/'v4_local_summary.json').write_text(json.dumps(summarize(rows),indent=2))
 (ROOT/'v4_local_summary.json').write_text(json.dumps(summarize(rows),indent=2))
 print(json.dumps(summarize(rows),indent=2))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('command',choices=['selftest','solver','preflight','run','offline']);p.add_argument('--model');p.add_argument('--gpu-layers',type=int,default=-1);p.add_argument('--fresh',action='store_true');a=p.parse_args();pr=protocol()
 if a.command=='selftest':from test_v4 import test;test()
 elif a.command=='solver':
  q=solver(pr);(ROOT/'v4_local_solver.json').write_text(json.dumps(q,indent=2));print(json.dumps({'direct':q['direct'],'planner_summary':q['planner_summary']},indent=2))
 elif a.command=='offline':
  out={};trials=[];refs=solver(pr);(ROOT/'offline_solver.json').write_text(json.dumps(refs,indent=2))
  for mode in ('neutral','attractor'):
   rows=[run_one(t,arm,seed,pr['budget'],Toy(mode),pr['heuristic_weight']) for t in pr['tasks'] for seed in range(20) for arm in ('A','B','C','D')];out[mode]=summarize(rows)
   for r in rows:
    trials.append(dict(mode=mode,**{k:r[k] for k in ('task','arm','seed','plan','verdict','model_queries','forced','noops','gain','zero_gain','engine_ns','model_ns','wall_ns')}))
    if r['verdict']['status']!='unknown':assert (r['verdict']['status']=='possible')==bool(next(x for x in refs['direct'] if x['task']==r['task'])['solutions'])
  (ROOT/'offline_trials.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in trials));(ROOT/'offline_results.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
 else:local_run(a,pr)
