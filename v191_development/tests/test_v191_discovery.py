import unittest,time,itertools,random,copy
from psolve import discovery_engine as A,inference_vm as F,forest_profile as P,layout_dsl as L,residual_unified as U,program_kernel as K,mission as M,reasoning as R,terms as T,denotation as N
class Discovery(unittest.TestCase):
 def task(self,s):return M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters={},term=s))
 def meter(self,cap=300000):return U.Meter(cap,time.monotonic()+15)
 def solve(self,s,answer,library=()):
  d=self.task(s);r=A.solve(d,300000,6,library=library);self.assertTrue(r['verified'],r);self.assertEqual(r['answer'],answer);self.assertLessEqual(r['total_paid'],300000)
  if r['chosen']=='discover':self.assertEqual(A.verify(d,r['certificate'],300000,time.monotonic()+15)[0],R.decode(r['certificate']['value']))
  return d,r
 def test_forest_random(self):
  rng=random.Random(191)
  for n in range(2,8):
   for _ in range(12):
    es=[(a,b) for a,b in itertools.combinations(range(n),2) if rng.random()<.35];order=list(range(n));rng.shuffle(order)
    p,_=P.recurrence(n,es,order,self.meter());self.assertEqual(p,P.brute(n,es,self.meter()))
    self.assertEqual(P.evaluate(n,p,self.meter()),sum(all(tuple(sorted((a,b))) not in es for a,b in zip(q,q[1:])) for q in itertools.permutations(range(n))))
 def test_inference_composition_and_transfer(self):
  s='count(q,permutations(integers(0,14)),forall(i,integers(0,13),abs(q[i]-q[i+1])>=3))'
  d,r=self.solve(s,19521035238)
  p=r['certificate']['program']['body']['proof'];self.assertEqual(p['input'],'finite_goal')
  f=F.fragment(p);self.assertIn('frontier_profile',f['ops']);self.assertNotIn('parameter',str(f))
  d2,r2=self.solve('count(q,permutations(integers(0,13)),forall(i,integers(0,12),abs(q[i]-q[i+1])>=4))',99133496,[f])
  self.assertTrue(r2['certificate']['program']['body']['proof']['learned'])
  tamper=copy.deepcopy(r2['certificate']);tamper['program']['body']['proof']['steps'].pop(2)
  with self.assertRaises(K.Invalid):A.verify(d2,tamper,300000,time.monotonic()+10)
 def test_alternate_profile(self):
  d=self.task('count(q,permutations(integers(0,5)),forall(i,integers(0,4),abs(q[i]-q[i+1])>=2))');m=self.meter()
  g=N.Goal.lower(d,m);v,p=F.synthesize('finite_goal',g,m)
  other=copy.deepcopy(p);other['steps'][4]={'rule':'explicit_profile','arg':None}
  self.assertEqual(F.replay('finite_goal',N.Goal.lower(d,self.meter()),other,self.meter()),v)
 def test_layout(self):
  vs=list(range(12));es=[(1<<i)|(1<<(i+4)) for i in range(8)];m=self.meter();a=L.adjacency(vs,es,m)
  es0=L.candidates(vs,a,m);self.assertLess(es0[0][0][1],L.cost(vs,a,m)[1])
  self.assertEqual(sorted(es0[0][3]),vs)
  with self.assertRaises(K.Invalid):L.order(['foreign'],1,vs,a,m)
  with self.assertRaises(K.Invalid):F.typecheck('finite_goal',['linear_dual','support_identity'])
 def test_directed_rejection(self):
  d=self.task('count(q,permutations(integers(0,6)),forall(i,integers(0,5),q[i+1]-q[i]!=1))')
  m=self.meter();g=N.Goal.lower(d,m)
  with self.assertRaises(U.Unsupported):F.synthesize('finite_goal',g,m)
 def test_scope(self):
  d,r=self.solve('maximum(q,subsets(integers(1,66)),total(i,q,1+i%4,True),forall(u,q,forall(v,q,forall(w,q,abs(u-v)!=4 and not (u+1==v and v+2==w)))))',78)
  self.assertEqual(r['certificate']['program']['proof']['input'],'subset_goal')
  # A closed false predicate forbids every nonempty selection but not empty.
  d=self.task('maximum(q,subsets(integers(1,5)),card(q),forall(u,q,forall(v,q,forall(w,q,False))))')
  m=self.meter();v,p=F.synthesize('subset_goal',(R.decode(d['term']),d['parameters']),m);self.assertEqual(v,0)
 def test_dual(self):
  d,r=self.solve('maximum(q,tuples(reals(-10,10),reals(-10,10)),q[0]+q[1],q[0]**2+q[1]**2<=25 and (q[0]-4)**2+2*q[1]**2<=20)','-4 + sqrt(-53 + 8*sqrt(62)) + sqrt(62)')
  p=copy.deepcopy(r['certificate']);p['program']['proof']['steps'][2]['arg']=[['q',0,1],['q',0,1]]
  with self.assertRaises((K.Invalid,U.Unsupported)):A.verify(d,p,300000,time.monotonic()+15)
 def test_budget(self):
  d=self.task('count(q,permutations(integers(0,14)),forall(i,integers(0,13),abs(q[i]-q[i+1])>=3))')
  for cap in [0,32,128]:
   r=A.solve(d,cap,2);self.assertFalse(r['verified']);self.assertLessEqual(r['total_paid'],cap)
