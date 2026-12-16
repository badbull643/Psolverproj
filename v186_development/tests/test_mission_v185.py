import unittest,time,random,itertools,json
from psolve import mission as M,residual_unified as U,construct_unified as C,mission_engine as E,open_growth as O,terms as T,reasoning as R
class Mission(unittest.TestCase):
 def query(self,e,p=None):return M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters=p or {},term=e))
 def check(self,e,expected=None):
  d=self.query(e);r=U.derive(d,400000,time.monotonic()+4)
  self.assertEqual(r['status'],'certified_exact',r)
  v=U.verify(d,r['certificate'],time.monotonic()+4)
  self.assertIs(type(v),type(T.fast(R.decode(d['term']))({})))
  self.assertEqual(v,T.fast(R.decode(d['term']))({}))
  if expected is not None:self.assertEqual(v,expected)
  return r
 def test_no_python(self):
  for x in ['__import__("os").system("true")','(lambda:1)()','[x for x in (1,2)]','(1).__class__','open("x")','count(x,integers(1,2),y==x)']:
   with self.assertRaises((M.Invalid,SyntaxError)):self.query(x)
 def test_count(self):self.check('count(q,sequences(integers(0,1),8),forall(i,integers(0,6),not(q[i]==1 and q[i+1]==1)))',55)
 def test_max(self):self.check('maximum(q,subsets(integers(1,6)),total(u,q,u*u),total(u,q,u)<=10)',52)
 def test_permutations(self):self.check('count(q,permutations(integers(0,4)),forall(i,integers(0,3),abs(q[i]-q[i+1])>=2))',14)
 def test_functions(self):self.check('count(q,functions(integers(1,5),integers(0,2)),forall(j,integers(0,2),count(i,integers(1,5),q[i]==j)<=3))',210)
 def test_decision(self):
  self.check('forall(q,integers(-5,7),q*q>=0)',True);self.check('forall(q,integers(-5,7),q>0)',False)
  self.check('exists(q,subsets(integers(1,4),2),total(i,q,i)==7)',True)
 def test_cells(self):self.check('count(q,subsets(cells(2,2),2),forall(i,q,i[0]==1))',1)
 def test_total(self):self.check('total(q,tuples(integers(0,3),integers(0,5)),q[0]+q[1],q[0]+q[1]<6)')
 def test_fuzz(self):
  rng=random.Random(185)
  for i in range(40):
   n=rng.randrange(2,7);k=rng.randrange(1,n+1);t=rng.randrange(1,15)
   self.check(f'count(q,subsets(integers(1,{n}),{k}),total(i,q,i*i)<={t})')
   self.check(f'count(q,sequences(integers(-1,1),{n}),forall(i,integers(0,{n-2}),q[i]+q[i+1]<={t%3-1}))')
 def test_not_universal(self):
  d=self.query('forall(x,reals(-1,1),x*x>=0)');self.assertEqual(U.derive(d,1000,time.monotonic()+1)['status'],'unresolved')
 def test_tampered(self):
  d=self.query('count(q,integers(1,10),q%2==0)');z=U.derive(d,10000,time.monotonic()+1)['certificate'];z['value']=['int',7]
  with self.assertRaises(ValueError):U.verify(d,z,time.monotonic()+1)
 def test_bound(self):
  d=self.query('count(q,integers(1,1000000),q%2==0)');z=U.derive(d,100,time.monotonic()+1);self.assertEqual(z['status'],'unresolved');self.assertLessEqual(z['paid'],100)
 def test_construct_and_promote(self):
  p=dict(schema=M.SCHEMA,kind='construct',parameters={},inputs=[dict(type='int',values=[-2,-1,0,1,2])]*2,output='pair',condition='result[0]==x0+x1 and result[1]==x0-x1')
  d=M.normalize(p);r=C.solve(d,30000,3)
  self.assertEqual(r['status'],'certified_construction',r);self.assertTrue(C.verify(d,r['certificate'])['contract'])
  cat,n,paid=C.promote(d,r,O.empty(),30000,2);self.assertTrue(n);O.validate_catalogue(cat)
  c=r['certificate'];c['expanded_cost']+=1
  with self.assertRaises(ValueError):C.verify(d,c)
 def test_controller(self):
  d=self.query('count(q,integers(1,10),q%2==0)')
  r=E.solve(d,3,20000,mode='integrated');self.assertEqual(r['answer'],5);self.assertTrue(r['verified'])
if __name__=='__main__':unittest.main()
