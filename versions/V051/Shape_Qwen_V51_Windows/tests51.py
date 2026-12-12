"""Deterministic offline checks. Never loads weights."""
import io,contextlib,copy,tempfile
import qwen51 as q
from proofcheck import check
from repair51 import symbolic,repair,conventional
from verify import oracle,verify
from offline import historical
def rejects(fn):
 try:fn()
 except (ValueError,KeyError):return
 raise AssertionError('expected rejection')
class Tape:
 def __init__(self):self.forward=0
 def reset(self):self.seen=[];self.n_tokens=0;self.ctx=self
 def eval(self,tokens):self.seen.extend(tokens);self.n_tokens+=len(tokens);self.forward+=len(tokens)
 @staticmethod
 def llama_get_logits_ith(ctx,i):
  assert i==-1
  return {15:10.,16:-10.}
def audit():
 if not __debug__:raise ValueError('Use Python without -O')
 p=q.locked();old=historical()
 assert len(p['token'])==42 and len(p['proof'])==51 and sum(len(x['methods']) for x in p['proof'])==60
 for t in [*q.T.values(),*q.OLD.values()]:
  X,opt,_,_=oracle(t);assert sorted(conventional(t))==X
  for s in [symbolic(t),symbolic(t,'C')]+[v for (name,_),v in old.items() if name==t['id']]:
   r=repair(t,s);assert check(t,r)==(opt,opt) and r['complete']
   for cap in (0,1,2,4):
    rr=repair(t,s,cap);lo,hi=check(t,rr)
    assert rr['nodes']<=cap and lo<=opt<=hi and rr['aborted']!=rr['complete']
   if r['trees'] and '0' in r['trees'][0]:
    bad=copy.deepcopy(r);del bad['trees'][0]['0'];rejects(lambda:check(t,bad))
    bad=copy.deepcopy(r);bad['trees'][0]['0']={'odd':['00000']};rejects(lambda:check(t,bad))
   bad=copy.deepcopy(r);bad['lower']+=1;rejects(lambda:check(t,bad))
 print('Verified historical repairs, hard controls, independent optima, cutoffs and damaged proofs.')
 # Fixed test vector at the logit interface. No Qwen scores produced.
 m=Tape()
 for t in q.T.values():
  for arm in 'CDT':
   r={'trace':[]};ids=q.digits(m,m,t,arm,([802,803],{i:[110+i] for i in range(8,33,5)},[909]),r)
   s=q.replay51(t,arm,r['trace'])
   assert ids==m.seen+[909] and [j for j in ids if j in (15,16)]==[15+int(v) for v in s]
   assert verify(t,s)['feasible']
   r['trace'][1]['chosen']^=1
   rejects(lambda:q.replay51(t,arm,r['trace']))
 print('All 42 token layouts, score wiring and tamper checks passed using fixed unit inputs.')
 with contextlib.redirect_stdout(io.StringIO()):
  for mode in ('proof','token'):
   with tempfile.TemporaryDirectory(dir=q.ROOT) as td:
    d=q.Path(td);jobs=p[mode];ids=['unit%03d'%i for i in range(len(jobs))]
    q.write(d/'private.json',dict(mode=mode,ids=ids,run='test',config={'plan':q.sha(q.canon(p))}))
    def put(j):
     q.write(d/(ids[j]+'.json'),dict(id=ids[j],request=jobs[j],run='test',trace=[],forward=0,status='failed',wall_ns=0,text=''))
    put(1);rejects(lambda:q.loadrun(d,p,mode));put(0)
    assert len(q.loadrun(d,p,mode)[1])==2;rejects(lambda:q.export(d,p,mode))
    for j in range(2,len(ids)):put(j)
    q.export(d,p,mode)
    if mode=='proof':
     with q.zipfile.ZipFile(d/'BLIND_V51.zip') as z:
      assert len(z.namelist())==len(ids)+2 and all(z.read(k+'.txt').endswith(b'[No answer]') for k in ids)
      g=z.read('grades.csv').decode()
     f=d/'g.csv';f.write_text(g.replace(',,',',1,'));rejects(lambda:q.analyse(d,p,f))
     f.write_text(g.replace(',,',',0,'));q.analyse(d,p,f)
     with (d/'paired.csv').open() as table:assert len(list(q.csv.DictReader(table)))==60
    else:
     with q.zipfile.ZipFile(d/'TOKEN_RESULTS_V51.zip') as z:assert len(q.json.loads(z.read('records.json')))==42
     # Exercise the ZIP reviewer on a fixture, without storing or reporting any test scores.
     from review_tokens import review
     meta=q.read(d/'private.json');meta['config'].update(weights=p['weights'],backend=p['backend'])
     q.write(d/'private.json',meta)
     def fixture(t,a):
      r={'trace':[]};q.digits(m,m,t,a,([802,803],{},[]),r);return r
     q.write(d/'startup_test.json',dict(logit_delta=0,canary=fixture(dict(A=[1,2,4,8,16],b=21),'T')))
     for j,x in enumerate(jobs):
      t=q.T[x['task']];a=x['arm'];r=fixture(t,a);ss=q.replay51(t,a,r['trace'])
      r.update(id=ids[j],request=x,run='test',wall_ns=0,forward=0,status='ok',audit=q.assess(t,ss))
      q.write(d/(ids[j]+'.json'),r)
     q.export(d,p,mode);review(d/'TOKEN_RESULTS_V51.zip')
 print('Passed lock, resume, blind export, score expansion and failure accounting. No model loaded.')
if __name__=='__main__':audit()
