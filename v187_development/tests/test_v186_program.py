import copy,itertools,random,time,unittest
from psolve import program_engine as P,program_kernel as K,mission as M,reasoning as R,terms as T,residual_unified as U,literal_eval as L
class AutonomousPrograms(unittest.TestCase):
 def query(self,s):return M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters={},term=s))
 def check(self,s,cat=None):
  d=self.query(s);r=P.solve(d,300000,5,cat)
  self.assertTrue(r['verified'],(s,r))
  expected=T.evaluate(R.decode(d['term']),{});v=R.decode(r['certificate']['value'])
  self.assertEqual((type(v),v),(type(expected),expected))
  self.assertLessEqual(r['total_paid'],300000)
  if r['chosen']=='program':self.assertEqual(P.verify(d,r['certificate'],300000,time.monotonic()+5)[0],expected)
  else:self.assertEqual(L.verify(d,r['certificate'],300000,time.monotonic()+5)[0],expected)
  return d,r
 def test_conditions(self):
  for o in ['count','exists','forall']:
   self.check(f'{o}(x,tuples(integers(-3,4),integers(-2,3)),(x[0]+x[1])%3==1)')
  self.check('count(x,sequences(integers(0,2),0),True)')
  self.check('count(x,subsets(integers(1,6),3),total(i,x,i)==10)')
  self.check('count(x,permutations(integers(1,5)),forall(i,integers(0,3),x[i]!=x[i+1]))')
  self.check('count(x,functions(integers(0,4),integers(0,2)),forall(j,integers(0,2),count(i,integers(0,4),x[i]==j)>0))')
 def test_scores(self):
  for o in ('total','minimum','maximum'):
   self.check(f'{o}(x,subsets(integers(-3,5)),total(i,x,i*i-i),total(i,x,i)<=3)')
  self.check('total(x,integers(1,8),1/x)')
  self.check('total(x,integers(1,8),total(y,integers(1,x),x*y))')
  self.check('maximum(x,integers(0,3),x>1)')
  self.check('total(x,integers(1,4),-3*x)')
 def test_fuzz(self):
  rng=random.Random(186)
  for _ in range(30):
   n=rng.randrange(2,6);t=rng.randrange(-2,10);k=rng.randrange(0,n+1)
   self.check(f'count(q,sequences(integers(-1,1),{n}),total(i,integers(0,{n-1}),q[i]*q[i])<={t})')
   self.check(f'maximum(q,subsets(integers(1,{n}),{k}),total(i,q,(i-2)*(i-2)),True)')
 def test_program_transfer(self):
  _,r=self.check('count(q,sequences(integers(0,1),9),forall(i,integers(0,7),q[i]!=q[i+1]))')
  cat,stats=P.harvest(P.empty(),r['certificate'],'training',10000);self.assertTrue(stats['new'])
  d,r=self.check('count(q,sequences(integers(0,2),11),forall(i,integers(0,9),q[i]!=q[i+1]))',P.prepare(cat))
  self.assertTrue(any(c['complete'] and c['executed']>1 for c in r['calls']),r['calls'])
  c=copy.deepcopy(r['certificate'])
  for step in c['program']:
   if step['op']=='call':
    step['expanded']=[9999];break
  else:self.fail('expected call')
  with self.assertRaises(K.Invalid):P.verify(d,c,300000,time.monotonic()+5)
 def test_quotient_algebras(self):
  for kind,value in [('count',6),('exists',True),('forall',False),('total',18),('minimum',3),('maximum',3)]:
   g=K.Graph(U.Meter(10000,time.monotonic()+2),kind,[(0,1,2),(4,5)])
   g.add((0,1),{r:g.alg.weight(3) if kind in ('total','minimum','maximum') else g.alg.one for r in itertools.product(range(3),range(2))})
   q=g.quotient(0);self.assertEqual(q['sizes'],[3]);g.eliminate(0);g.eliminate(1);self.assertEqual(g.finish(),value)
 def test_proof_and_cap(self):
  d,r=self.check('count(x,integers(1,8),x%2==0)')
  for mode in ['value','program','representation']:
   c=copy.deepcopy(r['certificate'])
   if mode=='value':c['value']=['int',9]
   if mode=='program':c['program']=[]
   if mode=='representation':c['representation']['nodes']+=1
   with self.assertRaises(K.Invalid):P.verify(d,c,300000,time.monotonic()+5)
  d=self.query('count(x,integers(1,1000000),x%2==0)');r=P.solve(d,1000,2);self.assertFalse(r['verified']);self.assertLessEqual(r['total_paid'],1000)
  d=self.query('forall(x,reals(-1,1),x*x>=0)');self.assertFalse(P.solve(d)['verified'])
