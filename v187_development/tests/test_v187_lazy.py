import copy,itertools,random,time,unittest
from psolve import mission as M,reasoning as R,terms as T,lazy_engine as P,real_symbolic as Z,literal_eval as L,program_kernel as K
class LazyPrograms(unittest.TestCase):
 def query(self,s):return M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters={},term=s))
 def check(self,s,expected=None,cat=None):
  d=self.query(s);r=P.solve(d,300000,5,catalogue=cat)
  self.assertTrue(r['verified'],(s,r))
  v=R.decode(r['certificate']['value'])
  if expected is None:expected=T.evaluate(R.decode(d['term']),{})
  self.assertEqual((type(v),v),(type(expected),expected))
  self.assertLessEqual(r['total_paid'],300000)
  if r['chosen']=='lazy':self.assertEqual(P.verify(d,r['certificate'],300000,time.monotonic()+5)[0],v)
  elif r['chosen']=='real-cells':self.assertEqual(Z.verify(d,r['certificate'],300000,time.monotonic()+5)[0],v)
  elif r['chosen']=='real-box':self.assertEqual(Z.verify_box(d,r['certificate'],300000,time.monotonic()+5)[0],v)
  else:self.assertEqual(L.verify(d,r['certificate'],300000,time.monotonic()+5)[0],v)
  return r
 def test_congruence(self):
  r=self.check('count(x,integers(-200,250),(x*x+2*x)%7==3 and x%5==2)')
  self.assertTrue(r['certificate']['program'])
  self.check('count(x,integers(-200,250),x%6==2 and x%9==5)')
  self.check('count(x,integers(-200,250),x%-7==-3)')
  self.check('minimum(x,integers(-200,250),x,x%7==3)')
  self.check('maximum(x,integers(-200,250),x,x%7==3)')
  self.check('total(x,integers(-200,250),(x*x)%7,x%5==3)')
  self.check('count(q,tuples(integers(-20,30),integers(-15,30)),(q[0]+q[1])%3==1 and (q[0]*q[1])%5==0)')
  self.check('count(x,integers(-200,250),x>11 and x%7==3)')
  self.check('count(x,integers(-50,50),((x/2)%3)>2)')
 def test_transfer_and_tamper(self):
  r=self.check('count(x,integers(1,1000000),x**2%13==4)',153846)
  cat=r['certificate']['templates'];self.assertTrue(cat)
  d=self.query('count(x,integers(-40,400),x**3%11==8)')
  rr=self.check('count(x,integers(-40,400),x**3%11==8)',cat=cat)
  self.assertTrue(rr['certificate']['template_calls'])
  c=copy.deepcopy(rr['certificate']);c['template_calls']=[]
  with self.assertRaises(K.Invalid):P.verify(d,c,300000,time.monotonic()+5)
  c=copy.deepcopy(rr['certificate']);c['program'][0]['full_cycles']+=1
  with self.assertRaises(K.Invalid):P.verify(d,c,300000,time.monotonic()+5)
 def test_finite_fuzz(self):
  rng=random.Random(187)
  for _ in range(25):
   n=rng.randrange(2,7);t=rng.randrange(-4,12);k=rng.randrange(n+1)
   self.check(f'count(q,sequences(integers(-1,1),{n}),total(i,integers(0,{n-1}),q[i]*q[i])<={t})')
   self.check(f'maximum(q,subsets(integers(1,{n}),{k}),total(i,q,(i-3)*(i-3)),True)')
   self.check(f'total(q,sequences(integers(-1,1),{n}),total(i,integers(0,{n-1}),q[i]),forall(i,integers(0,{n-2}),q[i]+q[i+1]<={t%3}))')
 def test_permutation_and_regions(self):
  self.check('count(q,permutations(integers(1,6)),forall(i,integers(0,4),abs(q[i]-q[i+1])>1))')
  self.check('count(q,tuples(cells(3,3),cells(3,3)),(q[0][0]-q[1][0])**2+(q[0][1]-q[1][1])**2==1)')
  self.check('maximum(q,tuples(integers(-12,12),integers(-12,12)),q[0]*q[1],q[0]*q[0]+q[1]*q[1]<=80)')
 def test_reals(self):
  self.check('count(x,reals(-3,3),(x*x-2)*(x-1)==0)',3)
  self.check('count(x,reals(-1,1),x*x==1)',2)
  self.check('count(x,reals(0,0),x==0)',1)
  self.check('count(x,reals(-1,1),x*x==-1)',0)
  self.check('minimum(x,reals(-5,5),(x*x-7)**2+4)',4)
  self.check('maximum(x,reals(-3,3),x*x,x*x<=2)',2)
  self.check('forall(x,reals(-2,2),x*x>=0)',True)
  self.check('forall(x,reals(-2,2),x*x>0)',False)
  self.check('exists(x,reals(-1,1),x*x==2)',False)
  self.check('forall(q,tuples(reals(-8,8),reals(-8,8)),not(q[0]*q[0]+q[1]*q[1]<=9) or q[0]+q[1]<=5)',True)
  self.check('exists(q,tuples(reals(-8,8),reals(-8,8)),q[0]*q[0]+q[1]*q[1]<16 and q[0]+q[1]>5)',True)
  r=P.solve(self.query('count(x,reals(-1,1),x*x>=0)'));self.assertFalse(r['verified'])
  r=P.solve(self.query('maximum(x,reals(0,1),x,x<1)'));self.assertFalse(r['verified'])
 def test_nested_literal_identity(self):
  from psolve import lazy_symbolic as S,residual_unified as U
  e=S.Expr(U.Meter(1000,time.monotonic()+1))
  a=e.lit((True,(False,)));b=e.lit((1,(0,)))
  self.assertNotEqual(a,b);self.assertIs(type(e.value(a)[0]),bool);self.assertIs(type(e.value(b)[0]),int)
  self.assertNotEqual(e.lit(frozenset((True,))),e.lit(frozenset((1,))))
 def test_budget(self):
  r=P.solve(self.query('count(x,integers(1,1000000000),x*x%127==3)'),100,2)
  self.assertFalse(r['verified']);self.assertLessEqual(r['total_paid'],100)
