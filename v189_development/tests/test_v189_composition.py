import unittest,random,copy,time,math
from psolve import composition_engine as E,proof_ir as I,denotation as D,mission as M,reasoning as R,terms as T,residual_unified as U,program_kernel as K
class Composition(unittest.TestCase):
 def task(self,s):return M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters={},term=s))
 def check(self,s,want=None,op=None,cap=300000):
  d=self.task(s);r=E.solve(d,cap,6);self.assertTrue(r['verified'],r);self.assertEqual(r['answer'],T.evaluate(R.decode(d['term']),{}) if want is None else want);self.assertLessEqual(r['total_paid'],cap)
  if op:self.assertEqual(r['chosen'],'composed',r);self.assertIn(op,r['structure']['operations'])
  if r['chosen']=='composed':self.assertEqual(E.verify(d,r['certificate'],cap,time.monotonic()+10)[0],R.decode(r['certificate']['value']))
  return d,r
 def test_signs(self):
  rng=random.Random(189)
  for _ in range(90):
   p=[rng.randrange(-5,6) for x in range(rng.randrange(1,6))];a,b=sorted([rng.randrange(-20,20),rng.randrange(-20,20)]);m=U.Meter(100000,time.monotonic()+4)
   s=D.signs(p,a,b,m);z={x:t for l,h,t in s for x in range(l,h+1)}
   self.assertEqual(len(z),b-a+1)
   for x in range(a,b+1):
    y=D.poly_eval(p,x);self.assertEqual(z[x],(y>0)-(y<0))
 def test_fibre(self):
  for s in ['count(q,tuples(integers(-30,40),integers(-11,11)),q[0]**2+q[1]**2<=150 and (q[0]-q[1])%5==1)',
            'minimum(x,integers(-70,80),x**4-19*x*x+3*x,x*x<=700)',
            'total(x,integers(-40,45),x**3+2*x,x*x>=50 and x%7==2)',
            'count(x,integers(-100,100),x**3-x!=0 and x*x<1000)']:
   self.check(s,op='fibre')
 def test_product(self):
  d,r=self.check('count(q,tuples(integers(1,1000000),integers(1,1000000)),q[0]%17==1 and q[1]%13==2)',((1000000-1)//17+1)*((1000000-2)//13+1),'product')
  p=copy.deepcopy(r['certificate']);p['program']['body']['children'].pop()
  with self.assertRaises(K.Invalid):E.verify(d,p,300000,time.monotonic()+5)
  self.check('total(q,tuples(integers(1,30),integers(1,31)),q[0]**2+q[1],q[0]%3==1 and q[1]%5==2)',op='product')
 def test_quotient_network(self):
  d,r=self.check('count(q,tuples(integers(1,100000),integers(1,100000)),(q[0]+q[1])%127==0 and q[0]*q[1]%19==0)',8070109,'project')
  self.assertIn('network',r['structure']['operations']);p=copy.deepcopy(r['certificate']);p['program']['body']['trace'][0]['full_cycles']+=1
  with self.assertRaises(K.Invalid):E.verify(d,p,300000,time.monotonic()+5)
 def test_nested(self):
  d,r=self.check('minimum(m,integers(1,12),m,exists(q,functions(integers(1,12),integers(1,m)),forall(i,integers(1,m),count(j,integers(1,12),q[j]==i)<=5)))',3,'aggregate')
  self.assertGreaterEqual(r['stats'].get('dual',0),1);p=copy.deepcopy(r['certificate']);p['program']['children'].pop(0)
  with self.assertRaises((K.Invalid,U.Unsupported)):E.verify(d,p,300000,time.monotonic()+5)
 def test_real_chart(self):
  d,r=self.check('maximum(q,tuples(reals(-5,5),reals(-5,5)),q[0]+q[1],q[0]**2+q[1]**2<=25 and q[0]<=1)','1 + 2*sqrt(6)','chart')
  p=copy.deepcopy(r['certificate']);p['program']['proof']['radicand']='1'
  with self.assertRaises(K.Invalid):E.verify(d,p,300000,time.monotonic()+5)
 def test_hyper(self):
  d,r=self.check('maximum(q,subsets(integers(1,54)),card(q),forall(u,q,forall(v,q,forall(w,q,u==v or u==w or v==w or u+v!=w))))',28,'hyper')
  p=copy.deepcopy(r['certificate']);p['program']['proof']['witness']=(1<<54)-1
  with self.assertRaises(K.Invalid):E.verify(d,p,300000,time.monotonic()+5)
  for k in range(2,12):
   self.check(f'maximum(q,subsets(integers(1,{k})),card(q),forall(u,q,forall(v,q,abs(u-v)!=1 and abs(u-v)!=3)))',op='hyper')
 def test_recurrence(self):
  self.check('count(q,sequences(integers(0,3),36),forall(i,integers(0,34),q[i]!=q[i+1]) and total(i,integers(0,35),q[i])==42 and count(i,integers(0,35),q[i]==3)==8)',16466961223856,'statistic')
  self.check('count(q,permutations(integers(0,10)),forall(i,integers(0,9),abs(q[i]-q[i+1])>=3))',521606,'statistic')
 def test_finite_fuzz(self):
  r=random.Random(190)
  for _ in range(20):
   a,b,k=[r.randrange(2,7) for j in range(3)]
   for s in [f'count(q,tuples(integers(-{a},{a}),integers(-{b},{b})),q[0]**2+q[1]**2<={k}*4 and q[0]*q[1]%3==1)',
             f'count(q,sequences(integers(0,2),{a}),total(i,integers(0,{a-1}),q[i])=={k} and forall(i,integers(0,{a-2}),q[i]!=q[i+1]))',
             f'total(q,tuples(integers(-{a},{a}),integers(1,{b})),q[0]**2+q[1],q[0]%3==1 and q[1]<=4)']:
    self.check(s)
 def test_budget(self):
  d=self.task('count(q,tuples(integers(1,100000),integers(1,100000)),(q[0]+q[1])%127==0 and q[0]*q[1]%19==0)')
  r=E.solve(d,40,2);self.assertFalse(r['verified']);self.assertLessEqual(r.get('total_paid',0),40)
