"""Independent concrete tests, full finite proof-state exploration, and adapter mock."""
import collections,copy,itertools,json,random,sys,types
from pathlib import Path
from proof import *
from v4 import protocol,run_one,Toy,validate_saved,Local,check_backend
ROOT=Path(__file__).resolve().parent

def ref_reach(s,hi):
 x=s['start'];seen={x};Q=collections.deque([x]);g=s['moves']
 while Q:
  v=Q.popleft()
  for m in g:
   z=v+m if s['kind']=='add' else v^m
   if z<=hi and z not in seen:seen.add(z);Q.append(z)
 return seen

def statekey(st):return (tuple(tuple(d) for d in st.snapshot()),tuple(c is not None for c in st.exact),tuple(c is not None for c in st.coarse))

def explore(t):
 sol=direct(t)['solutions'];s=State(t);Q=collections.deque([s]);seen={statekey(s)};n=checks=term=0;shortest=None;best=None
 while Q:
  st=Q.popleft();n+=1
  assert all(all(v in st.dom[i] for i,v in enumerate(w)) for w in sol)
  verdict=st.verdict();assert replay(t,st.events,verdict)
  if verdict['status']!='unknown':
   term+=1;assert (verdict['status']=='possible')==bool(sol)
   if shortest is None:shortest=len(st.events);best=[e['action'] for e in st.events]
   continue
  elig,excluded=st.eligible();assert elig
  for a in excluded:
   v=copy.deepcopy(st);v.step(a);assert statekey(v)==statekey(st);checks+=1
  for a in elig:
   v=copy.deepcopy(st);v.step(a);k=statekey(v)
   if k not in seen:seen.add(k);Q.append(v)
 return {'task':t['id'],'states':n,'terminal_states':term,'dominance_checks':checks,'minimum_actions':shortest,'example_plan':best}

def test():
 rng=random.Random(4281);pr=protocol();stats={'station_certificates':0,'pointwise_checks':0,'witness_checks':0,'corrupt_certificates_rejected':0,'random_complete_plans':0,'corrupt_proofs_rejected':0,'trace_replay':0}
 for kind in ('add','xor'):
  for _ in range(200):
   g=sorted(rng.sample(range(1,16 if kind=='add' else 32),rng.randint(1,5)));s=dict(kind=kind,moves=g,start=rng.randint(0,8),lo=0,hi=31 if kind=='xor' else 80);R=ref_reach(s,s['hi']);c=local_exact(s);d=local_coarse(s);assert check_fact(s,c) and check_fact(s,d);stats['station_certificates']+=2
   for v in range(s['hi']+1):
    assert accepts(s,c,v)==(v in R);assert v not in R or accepts(s,d,v);stats['pointwise_checks']+=1
    if v in R:
     w=construct(s,c,v)
     if kind=='add':assert s['start']+sum(a*b for a,b in zip(g,w['counts']))==v and min(w['counts'])>=0
     else:
      x=s['start']
      for i in w['word']:x^=g[i]
      assert x==v
     stats['witness_checks']+=1
   bad=copy.deepcopy(c)
   if kind=='add':bad['D'][0]=1
   else:bad['words']['0']=[0]
   assert not check_fact(s,bad);stats['corrupt_certificates_rejected']+=1
 for z in range(100):
  lo=rng.randint(3,9);hi=rng.randint(15,25);offs=[0,rng.randint(-2,3),rng.randint(-2,3)];stations=[]
  for o in offs:
   k=rng.choice(['add','xor']);stations.append(dict(kind=k,start=rng.randint(0,9),lo=lo+o,hi=hi+o,moves=sorted(rng.sample(range(1,15 if k=='add' else 32),rng.randint(1,4)))))
  t=dict(id='test',stations=stations,links=[[0,1,offs[1]],[1,2,offs[2]-offs[1]]]);D=[ref_reach(s,s['hi'] if s['kind']=='add' else 31) for s in stations];sol=[]
  for x in range(lo,hi+1):
   if all(x+o in R for o,R in zip(offs,D)):sol.append([x+o for o in offs])
  assert direct(t)['solutions']==sol
  for arm in ('S','U','H'):
   r=run_one(t,arm,z,200);assert r['verdict']['status']!='unknown' and (r['verdict']['status']=='possible')==bool(sol);stats['random_complete_plans']+=1
   bad=copy.deepcopy(r['events']);bad[0]['gain']+=1;assert not replay(t,bad,r['verdict']);stats['corrupt_proofs_rejected']+=1
   if r['verdict']['status']=='possible':
    bad=copy.deepcopy(r['verdict']);bad['witness'][0]['value']+=1;assert not replay(t,r['events'],bad);stats['corrupt_proofs_rejected']+=1
 # Frozen proof-state graph: shortest plan and every tested dominance exclusion.
 graph=[explore(t) for t in pr['tasks']]
 # Controller replay, prefix resume, rejection of wrong/duplicate record.
 ts={t['id']:t for t in pr['tasks']};rows=[run_one(ts[s['task']],s['arm'],s['seed'],pr['budget'],Toy('attractor'),pr['heuristic_weight']) for s in pr['schedule']];rows=json.loads(json.dumps(rows));validate_saved(rows,pr);validate_saved(rows[:7],pr);stats['trace_replay']=len(rows)+7
 bad=copy.deepcopy(rows);bad[0]['trace'][0]['action']=(bad[0]['trace'][0]['action']+1)%8
 try:validate_saved(bad,pr);raise AssertionError('accepted corrupted trace')
 except RuntimeError:pass
 try:validate_saved(rows+[rows[0]],pr);raise AssertionError('accepted duplicate row')
 except RuntimeError:pass
 # Mock the exact native API used by Local. No GPU or real model involved.
 class FakeLlama:
  def __init__(self,**kwargs):self.ctx=self;self.tokens=[]
  def tokenize(self,b,**kwargs):return list(b) if len(b)<=1 else [256+int.from_bytes(b[i:i+4],'little') for i in range(0,len(b),4)]
  def detokenize(self,z):return bytes(z)
  def reset(self):self.tokens=[]
  def eval(self,z):self.tokens.extend(z)
 def logits(ctx,i):return [((sum(ctx.tokens)+j*len(ctx.tokens))%103)/10 for j in range(256)]
 lib=types.SimpleNamespace(Llama=FakeLlama,llama_get_logits_ith=logits,llama_supports_gpu_offload=lambda:True)
 prev=sys.modules.get('llama_cpp');sys.modules['llama_cpp']=lib
 try:
  m=Local('mock',-1);check_backend(m,pr['tasks'][:2]);m.fresh=True;check_backend(m,pr['tasks'][:1]);stats['mock_adapter']='passed'
  # Actual mock score / receipt loop, all arms.
  for a in ('A','B','C','D'):run_one(pr['tasks'][0],a,2,8,m)
 finally:
  if prev is None:del sys.modules['llama_cpp']
  else:sys.modules['llama_cpp']=prev
 out={'tests':stats,'proof_state_graph':graph};(ROOT/'verification.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2));print('ALL TESTS PASSED')
if __name__=='__main__':test()
