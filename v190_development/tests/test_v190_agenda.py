import unittest,time,copy,random,itertools
from psolve import agenda_engine as A,agenda_rules as Q,mission as M,reasoning as R,terms as T,residual_unified as U,program_kernel as K,denotation as N,hyper_frontier as H,injective_program as F
class AgendaTest(unittest.TestCase):
 def task(self,s):return M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters={},term=s))
 def solve(self,s,want,cap=300000,quantum=1024):
  d=self.task(s);r=A.solve(d,cap,6,quantum=quantum);self.assertTrue(r['verified'],r);self.assertEqual(r['answer'],want);self.assertLessEqual(r['total_paid'],cap)
  self.assertEqual(sum(r['agenda']['counts'].values()),r['total_paid'])
  if r['chosen']=='agenda':self.assertEqual(A.verify(d,r['certificate'],cap,time.monotonic()+10)[0],R.decode(r['certificate']['value']))
  return d,r
 def test_continuations(self):
  d,r=self.solve('count(q,tuples(integers(1,100000),integers(1,100000)),(q[0]+q[1])%127==0 and q[0]*q[1]%19==0)',8070109,quantum=1024)
  st=r['agenda']['stats'];self.assertGreater(st.get('suspended',0),0);self.assertGreater(st.get('resumed',0),0);self.assertGreater(st.get('open_hole',0),0);self.assertGreater(st.get('solved_obligation',0),0)
  self.assertGreater(r.get('replay_memo_hits',0),0)
 def test_reuse(self):
  d,r=self.solve('(count(x,integers(1,1000000000),x%17==3)>10) and (count(x,integers(1,1000000000),x%17==3)>20)',True)
  self.assertGreater(r['agenda']['stats'].get('reused_subproof',0),0)
  b=A.solve(d,300000,6,reuse=False);self.assertTrue(b['verified']);self.assertEqual(b['answer'],True);self.assertEqual(b['agenda']['stats'].get('reused_subproof',0),0)
 def test_tiny_budget(self):
  d=self.task('count(q,tuples(integers(1,100000),integers(1,100000)),(q[0]+q[1])%127==0 and q[0]*q[1]%19==0)')
  for cap in (0,1,20,128):
   r=A.solve(d,cap,2);self.assertLessEqual(r['total_paid'],cap);self.assertFalse(r['verified'])
 def test_partition(self):
  d=self.task('count(q,tuples(integers(-4,4),integers(-3,3)),q[0]*q[1]%3==1)')
  m=U.Meter(300000,time.monotonic()+5);g=N.Goal.lower(d,m);before=tuple(g.e.slots)
  h=list(Q.split(g,0,m));self.assertEqual(tuple(g.e.slots),before);self.assertEqual(sum(x.size() for x in h),g.size())
  program={'op':'lower','body':{'op':'split','slot':0,'children':[{'op':'lazy'},{'op':'lazy'}]}}
  want=T.evaluate(R.decode(d['term']),{});cert=dict(kind='v190_agenda',task_digest=M.digest(d),program=program,value=R.encode(want))
  self.assertEqual(A.verify(d,cert,300000,time.monotonic()+5)[0],want)
  cert['program']['body']['children'].pop()
  with self.assertRaises(K.Invalid):A.verify(d,cert,300000,time.monotonic()+5)
 def test_random_frontier(self):
  rng=random.Random(190)
  for n in range(2,10):
   for _ in range(6):
    es=tuple(sorted(set(sum(1<<v for v in rng.sample(range(n),rng.randrange(2,min(4,n)+1))) for i in range(n))))
    w=[rng.randrange(1,6) for i in range(n)];o=list(range(n));rng.shuffle(o);m=U.Meter(300000,time.monotonic()+5)
    v,_=H.run((1<<n)-1,es,w,o,m)
    self.assertEqual(v,max(sum(w[i] for i in range(n) if x>>i&1) for x in range(1<<n) if all(x&h!=h for h in es)))
  with self.assertRaises(K.Invalid):H.run(7,(3,),[1,1,1],[0,0,2],U.Meter(100,time.monotonic()+2))
 def test_injective(self):
  d,r=self.solve('count(q,permutations(integers(0,11)),forall(i,integers(0,10),abs(q[i]-q[i+1])>=3))',6564318)
  self.assertIn('injective',r['structure']['operations'])
  cert=copy.deepcopy(r['certificate']);cert['program']['body']['order'][1]=cert['program']['body']['order'][0]
  with self.assertRaises(K.Invalid):A.verify(d,cert,300000,time.monotonic()+10)
  bad=self.task('count(q,sequences(integers(0,4),3),q[0]!=q[1])')
  m=U.Meter(100000,time.monotonic()+2);g=N.Goal.lower(bad,m)
  with self.assertRaises(U.Unsupported):F.run(g,m)
 def test_chart(self):
  d,r=self.solve('maximum(q,tuples(reals(-10,10),reals(-10,10)),q[0]+q[1],q[0]**2+q[1]**2<=25 and (q[0]-4)**2+q[1]**2<=9)',7)
  self.assertIn('multi_chart',r['structure']['operations'])
  c=copy.deepcopy(r['certificate']);c['program']['proof']['others']=[]
  with self.assertRaises(K.Invalid):A.verify(d,c,300000,time.monotonic()+5)
 def test_recovered(self):
  self.solve('maximum(q,subsets(integers(0,52)),card(q),forall(u,q,forall(v,q,u==v or abs(u-v)!=1 and abs(u-v)!=5 and abs(u-v)!=8)))',18)
  self.solve('maximum(q,subsets(integers(0,109)),card(q),forall(u,q,forall(v,q,u==v or abs(u-v)!=2 and abs(u-v)!=11)))',52)
 def test_fuzz(self):
  for a in range(2,8):
   for s in (f'count(q,tuples(integers(-{a},{a}),integers(1,9)),q[0]*q[1]%3==1 and q[0]**2+q[1]<=25)',f'total(q,tuples(integers(-{a},{a}),integers(1,6)),q[0]**3+q[1],q[0]%3==1 and q[1]<5)',f'count(q,permutations(integers(0,{a})),forall(i,integers(0,{a-1}),abs(q[i]-q[i+1])>=2))'):
    d=self.task(s);self.solve(s,T.evaluate(R.decode(d['term']),{}))
