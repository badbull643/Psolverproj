import json,time,unittest
from pathlib import Path
from psolve import lean_engine as L,base_engine as B,base_objects as O,semantic as S,cross_checker as C,residual_unified as U
ROOT=Path(__file__).resolve().parents[1]
class Cross(unittest.TestCase):
 def setUp(self):self.lib=json.loads((ROOT/'combined_v206.json').read_text())
 def check(self,s,p,v):
  d=dict(schema='psolver-v185',kind='evaluate',parameters=p,term=s)
  r=L.solve(d,self.lib);self.assertTrue(r['verified'],r);self.assertEqual(r['answer'],v);self.assertIs(type(r['answer']),type(v))
  a=O.Arena(U.Meter(300000,time.monotonic()+10));t=B.mission_task(a,d);w=a.unpack(r['certificate']);q=a.value(C.Checker(a,a.m).check(t,w));self.assertEqual(str(q) if type(v) is str else q,v)
  return d,r
 def test_count(self):self.check('count(x,integers(lo,hi),x%k==r)',dict(lo=1,hi=9,k=3,r=1),3)
 def test_dependent(self):self.check('total(x,integers(lo,hi),total(y,integers(lo,x),y))',dict(lo=1,hi=4),20)
 def test_logic(self):self.check('exists(x,integers(lo,hi),x*x==n)',dict(lo=1,hi=5,n=9),True)
 def test_telescope(self):self.check('total(x,integers(lo,hi),x*x)',dict(lo=1,hi=10000),333383335000)
 def test_lazy_guard(self):self.check('total(x,integers(lo,hi),1/x,x!=zero)',dict(lo=0,hi=2,zero=0),'3/2')
 def test_tamper_cover(self):
  d,r=self.check('count(x,integers(lo,hi),x%k==r)',dict(lo=1,hi=9,k=3,r=1),3)
  a=O.Arena(U.Meter(300000,time.monotonic()+10));t=B.mission_task(a,d);w=a.unpack(r['certificate']);child=w.args[1].args[0];p,q=child.args[1].args
  bad=B.proof(a,child.args[0],'semantic-step',p,a.seq(*q.args[:-1]));root=B.proof(a,t,'semantic-root',bad)
  with self.assertRaises(B.Invalid):C.Checker(a,a.m).check(t,root)
 def test_empty_without_legacy(self):
  d=dict(schema='psolver-v185',kind='evaluate',parameters=dict(lo=1,hi=9),term='count(x,integers(lo,hi),x%2==0)')
  self.assertFalse(L.solve(d,[])['verified'])
 def test_preserved_v205(self):
  d=json.loads((ROOT.parent/'v205_development/cases/v205_fresh/01.json').read_text())
  self.assertEqual(L.solve(d,self.lib)['answer'],19)
 def test_foreign_task(self):
  d,r=self.check('count(x,integers(lo,hi),x%k==r)',dict(lo=1,hi=9,k=3,r=1),3)
  a=O.Arena(U.Meter(300000,time.monotonic()+10));w=a.unpack(r['certificate']);d['parameters']['hi']=10;t=B.mission_task(a,d)
  with self.assertRaises(B.Invalid):C.Checker(a,a.m).check(t,w)
if __name__=='__main__':unittest.main()
