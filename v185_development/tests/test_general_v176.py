import unittest, tempfile,time,itertools,math,json
from pathlib import Path
from psolve import general_integration as G,residual_count as F,additive_states as A,real_witness as W,terms as T,reasoning as R,projection as P
from psolve.spec import Spec
class General(unittest.TestCase):
 def make(self,body,params=None):
  d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup);p=Path(d.name)/'case.py';p.write_text('PARAMS='+repr(params or {})+'\nq,i,j,u=map(var,("q","i","j","u"))\n'+''.join(f'{k}=param({k!r})\n' for k in (params or {}))+'PROBLEM='+body+'\n');return str(p)
 def exact(self,body,expected,route=None):
  p=self.make(body);s=Spec(p);r,_=G.solve(p,5,None,0,lambda *a:({'answer':None},'fallback'));self.assertEqual(r['answer'],expected,r)
  self.assertEqual(r['evidence_status'],'certified_exact');self.assertIs(type(r['answer']),type(expected))
  if route:self.assertEqual(r['native_route']['route'],route)
  return r
 def test_sequence(self):
  self.exact('count(q,sequences(integers(0,1),8),forall(i,integers(0,6),~((q[i]==1)&(q[i+1]==1))))',55,'residual')
 def test_permutation(self):
  e=sum(all(abs(a-b)>=2 for a,b in zip(p,p[1:])) for p in itertools.permutations(range(5)))
  self.exact('count(q,permutations(integers(0,4)),forall(i,integers(0,3),abs(q[i]-q[i+1])>=2))',e,'residual')
 def test_aggregate_functions(self):
  e=sum(all(p.count(a)<=3 for a in range(3)) for p in itertools.product(range(3),repeat=5))
  self.exact('count(q,functions(integers(1,5),integers(0,2)),forall(j,integers(0,2),count(i,integers(1,5),q[i]==j)<=3))',e,'residual')
 def test_weighted(self):
  e=max(sum(x*x for x in a) for k in range(7) for a in itertools.combinations(range(1,7),k) if sum(a)<=10)
  self.exact('maximum(q,subsets(integers(1,6)),total(u,q,u*u),total(u,q,u)<=10)',e,'additive')
 def test_fixed_count(self):
  self.exact('count(q,subsets(integers(1,5),2),total(u,q,u)==5)',2,'additive')
 def test_real(self):
  self.exact('forall(q,tuples(reals(-4,4),reals(-4,4)),(q[0]**2+q[1]**2>16)|(q[0]+q[1]<=5))',False,'real_witness')
 def test_wrong_cert(self):
  s=Spec(self.make('count(q,sequences(integers(0,1),4),q[0]!=q[1])'));z=F.compose(F.desc(s.term,s.params),time.monotonic()+2);z['value']+=1
  with self.assertRaises(ValueError):F.verify(z)
 def test_nested_bool(self):
  # Do not replace Boolean coercion with an integer in a larger expression.
  self.exact('count(q,sequences(integers(0,2),2),((True & q[0]) == 2))',0,'residual')
 def test_distinct_predicates(self):
  self.exact('count(q,sequences(integers(0,2),3),(count(i,integers(0,2),q[i]==1)==1)&(count(i,integers(0,2),q[i]==2)==1))',6,'residual')
 def test_constant_false(self):
  self.exact('count(q,sequences(integers(0,1),3),False & (q[0]==1))',0,'residual')
 def test_unavailable(self):
  p=self.make('count(u,reals(-10,10),u**2==2)');self.assertEqual(G.decide(Spec(p))[0],'legacy')
 def test_index_fail(self):
  s=Spec(self.make('count(q,sequences(integers(0,1),3),q[q[0]]==1)'))
  with self.assertRaises(F.Unsupported):F.compose(F.desc(s.term,s.params),time.monotonic()+2)
 def test_small_fuzz(self):
  for n in range(2,7):
   for d in range(1,n):
    s=Spec(self.make(f'count(q,sequences(integers(0,1),{n}),forall(i,integers(0,{n-d-1}),q[i]+q[i+{d}]<=1))'))
    e=sum(s.holds(x,s.params) for x in s.space(s.params));z=F.compose(F.desc(s.term,s.params),time.monotonic()+2);self.assertEqual(z['value'],e)
 def test_partial_replay(self):
  s=Spec(self.make('maximum(q,subsets(integers(1,8)),card(q),forall(i,q,forall(j,q,(i==j)|(abs(i-j)!=1))))'))
  cert=P.projection(P.descriptor(s.term,s.params),8);r=P.solve(cert,node_cap=32,restarts=2)
  self.assertFalse(cert['complete']);P.verify_result(cert,r);self.assertLessEqual(r['lower'],4);self.assertGreaterEqual(r['upper'],4)
if __name__=='__main__':unittest.main()
