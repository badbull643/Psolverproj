"""Deterministic policy and storage unit tests only. No language model here."""
import qwen50 as q,fast,io,contextlib,tempfile,copy
from controller import *
from verify import verify
def rejects(fn):
 try:fn()
 except (ValueError,FileNotFoundError):return
 raise AssertionError('expected rejection')
p=q.locked()
assert len(p['schedule'])==72
for t in q.T.values():
 assert len({prompt(t,a) for a in 'BHCD'})==1
 for arm in 'ABHCD':
  ctrl=Controller(t,arm);s='';trace=[]
  for i in range(33):
   # Fixed test vectors stress both hard exclusions and ties. No study output.
   raw=[[20.,-20.],[-20.,20.],[0.,0.]][i%3]
   step=ctrl.decide(s,raw);trace.append(step);s+=str(step['chosen'])
  assert replay(t,arm,trace)==s
  obj=verify(t,s)
  if arm in 'HCD':assert obj['feasible'] and obj['rows_ok']
  trace[-1]['chosen']^=1
  rejects(lambda:replay(t,arm,trace))
# Qwen V49 P4: x4=1 forces x8=1 under E4. Find a live prefix.
t=q.T['P4'];c=Controller(t,'H')
from verify import oracle
x=next(x for x in oracle(t)[0] if x[3]=='1')
e=c.decide(x[:7],[99.,0.]);assert e['forced'] and e['chosen']==1 and e['override']
print('P4 contradicted digit excluded:',x[:7],e['excluded'])
with tempfile.TemporaryDirectory(dir=q.ROOT) as td:
 d=q.Path(td);ids=['unit%03d'%j for j in range(72)]
 meta=dict(config={'plan':q.sha(q.canon(p))},ids=ids,run='test')
 q.write(d/'private.json',meta)
 def save(i):
  r=dict(id=ids[i],request=p['schedule'][i],run='test',status='failed',text='',finish=None,tokens=None,trace=[],policy_ns=0,forward=0,wall_ns=0)
  q.write(d/(ids[i]+'.json'),r)
 save(1);rejects(lambda:q.loadrun(d,p));save(0);assert len(q.loadrun(d,p)[1])==2
 rejects(lambda:q.export(d,p))
 for i in range(2,72):save(i)
 with contextlib.redirect_stdout(io.StringIO()):q.export(d,p)
 with q.zipfile.ZipFile(d/'BLIND_V50.zip') as z:
  assert len(z.namelist())==74
  g=z.read('grades.csv').decode()
  for k in ids:assert z.read(k+'.txt').endswith(b'[No answer]')
 f=d/'test.csv';f.write_text(g.replace(',,',',1,'));rejects(lambda:q.analyse(d,p,f))
 f.write_text(g.replace(',,',',0,'))
 with contextlib.redirect_stdout(io.StringIO()):q.analyse(d,p,f)
 assert q.read(d/'summary.json')['P']['C']['failed']==6
 q.write(d/'manifest.json',{})
 with contextlib.redirect_stdout(io.StringIO()):fast.export(d,[x for x in q.loadrun(d,p)[1] if x['request']['arm']!='F'])
 with q.zipfile.ZipFile(d/'TOKEN_RESULTS_V50.zip') as z:assert len(q.json.loads(z.read('traces.json')))==60
print('Policy tests, tamper detection, resume and missing-record exports passed. No inference.')
# Test wiring only. A fixed adversarial digit vector is a unit fixture, not inference.
class Tape:
 def __init__(self):self.forward=0
 def reset(self):self.seen=[];self.n_tokens=0;self.ctx=self
 def eval(self,tokens):self.seen.extend(tokens);self.n_tokens+=len(tokens);self.forward+=len(tokens)
 @staticmethod
 def llama_get_logits_ith(ctx,i):
  assert i==-1
  return {15:10.,16:-10.}
M=Tape();canary=dict(A=[1,2,4,8,16],b=21)
for a in 'ABHCD':
 r={'trace':[]}
 L=([801,802,803],{i:[100+i] for i in range(8,33,5)},[909])
 ids=q.digits(M,M,canary,a,L,r)
 s=replay(canary,a,r['trace'])
 assert ids==M.seen+[909]
 assert [x for x in ids if x in (15,16)]==[15+int(ch) for ch in s]
 assert s[:5]==('10101' if a in 'HCD' else '00000')
 assert len(M.seen)==41
print('Digit commitment and proof handoff wiring passed using fixed unit inputs only.')
