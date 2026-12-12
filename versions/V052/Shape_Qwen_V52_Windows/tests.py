"""Offline tests with fixed unit inputs at the token interface. Never loads weights."""
import tempfile,copy,contextlib,io
import qwen52 as q
import verify,compare
from engine import *
def reject(f):
 try:f()
 except (ValueError,KeyError):return
 raise AssertionError('corruption accepted')
class Wire:
 def __init__(self):self.sent=[]
 def read(self,i,j):return [2.,3.,4.,1.,0.]
 def push(self,d):self.sent.append(d)
def test(p):
 if not __debug__:raise ValueError('Enable assertions')
 assert len(p['jobs'])==48 and len(p['rows'])==24
 for kind in ('raw','xor2','affine','pair','deep'):
  assert grammar(kind)=={c:sum(b<<i for i,b in enumerate(s)) for c,s in verify.language(kind).items()}
 # All three labels pairwise overlap but the intersection is empty.
 A=[3,5,6]+[7]*13
 assert not compare.conflicts(A,2) and compare.conflicts(A)==[(0,1,2)]
 assert len(exact(A)[0])==1 and decode(A,grammar(),[]) is None
 reject(lambda:exact([0]*16));reject(lambda:exact([1]*15))
 for A in ([3]*16,[1,2]*8,[1<<int(sum(x)%2) for x in verify.X],*[x['answers'] for x in p['rows']]):
  code,_=exact(A);proof=explain(A,code)
  verify.check(A,'pair',code,proof['decoder'])
  assert len(code)==len(verify.direct(A)[0])==len(compare.cover(A)[0])
  bad=proof['decoder'].copy();bad[next(iter(bad))]=5
  reject(lambda:verify.check(A,'pair',code,bad))
 print('All grammars and 27 exact comparisons passed. Invalid and incomplete certificates rejected.')
 with tempfile.TemporaryDirectory(dir=q.ROOT) as folder:
  d=q.Path(folder);cfg=dict(plan=q.sha(q.dump(p)),weights=q.WEIGHT,backend=p['backend'])
  q.save(d/'run.json',dict(run='unit',config=cfg))
  a=[];q.drive(q.CANARY,'obligation',Wire(),a)
  q.save(d/'check_test.json',dict(tests=[a,a],delta=0,setup_ns=0))
  for i,j in enumerate(p['jobs']):
   A=q.task(p,j)['answers'];wire=Wire();t=[];r=q.drive(A,j['arm'],wire,t)
   assert wire.sent==[e['chosen'] for e in t] and r==q.replay(A,j['arm'],t)
   assert t
   bad=copy.deepcopy(t);bad[0]['chosen']^=1
   reject(lambda:q.replay(A,j['arm'],bad))
   rec=dict(status='ok',run='unit',job=j,initial=100,labels=[5]*4,trace=t,result=r,wall_ns=0,forward=100+8*len(r['code']))
   q.save(d/('%03d.json'%i),rec)
   if i==0:
    assert len(q.prior(d,p,cfg)[1])==1
    reject(lambda:q.export(d,p,cfg))
    q.save(d/'002.json',rec);reject(lambda:q.prior(d,p,cfg));(d/'002.json').unlink()
  with contextlib.redirect_stdout(io.StringIO()):
   q.export(d,p,cfg)
   q.save(d/'047.json',dict(status='failed',run='unit',job=j,trace=[],error='test',forward=0,wall_ns=0))
   q.export(d,p,cfg)
 print('48 fixed-input wiring checks, trace tampering, resume and export passed. No Qwen inference.')
if __name__=='__main__':test(q.locked())
