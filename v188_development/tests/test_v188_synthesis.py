import unittest,time,copy,random
from psolve import synthesis_engine as S,mission as M,terms as T,reasoning as R,lazy_symbolic as L,residual_unified as U,program_kernel as K,transform_core as C
from psolve import cover_transform as G,fiber_transform as F,state_transform as D
class Synthesis(unittest.TestCase):
    def query(self,t):return M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters={},term=t))
    def lower(self,t):
        d=self.query(t);m=U.Meter(3000000,time.monotonic()+10);e,c,s,k=L.lower(d,m);return d,m,e,c,s,k
    def brute(self,d):return T.evaluate(R.decode(d['term']),{})
    def solve(self,t,route,truth=None):
        d=self.query(t);r=S.solve(d);self.assertTrue(r['verified'],r);self.assertEqual(r['certificate']['transformation'],route)
        self.assertEqual(r['answer'],self.brute(d) if truth is None else truth);self.assertLessEqual(r['total_paid'],300000)
        self.assertEqual(S.verify(d,r['certificate'],300000,time.monotonic()+10)[0],R.decode(r['certificate']['value']))
        return d,r
    def test_cover(self):
        d,r=self.solve('maximum(q,subsets(integers(1,24)),total(i,q,i%5+1),forall(i,q,forall(j,q,abs(i-j)!=1 and abs(i-j)!=3)))','preferred_cover',38)
        cert=copy.deepcopy(r['certificate']);cert['proof']['tree']=['cover',[]]
        with self.assertRaises(K.Invalid):S.verify(d,cert,300000,time.monotonic()+10)
        cert=copy.deepcopy(r['certificate']);cert['proof']['witness']=(1<<24)-1
        with self.assertRaises(K.Invalid):S.verify(d,cert,300000,time.monotonic()+10)
    def test_cover_fuzz(self):
        rng=random.Random(188)
        for j in range(12):
            n=rng.randrange(4,9);a=rng.randrange(1,4);b=rng.randrange(2,5)
            # Preference inversion for minimization, with mixed signs.
            for t in [f'maximum(q,subsets(integers(1,{n})),total(i,q,i%5-1),forall(i,q,forall(j,q,abs(i-j)!={a} and abs(i-j)!={b})))',
                      f'minimum(q,sequences(integers(0,1),{n}),total(i,integers(0,{n-1}),-q[i]),forall(i,integers(0,{n-2}),q[i]+q[i+1]<=1))']:
                d,m,e,c,s,k=self.lower(t)
                try:p=G.construct(e,c,s,k)
                except U.Unsupported:continue
                engine=G.Search(p,m,[[0,1],[0,2]]);p0=engine.proof()
                self.assertEqual(G.check(p,p0,m),self.brute(d))
    def test_hyperedge(self):
        d,m,e,c,s,k=self.lower('maximum(q,sequences(integers(0,1),8),total(i,integers(0,7),q[i]),forall(i,integers(0,5),q[i]+q[i+1]+q[i+2]<=2))')
        p=G.construct(e,c,s,k);self.assertTrue(p['high']);v=G.check(p,G.Search(p,m,[]).proof(),m);self.assertEqual(v,self.brute(d))
    def test_fibre_fuzz(self):
        rng=random.Random(189)
        for j in range(30):
            a=rng.randrange(-5,6);b=rng.randrange(-12,13);mod=rng.choice([-7,-3,2,5]);res=rng.randrange(-10,11)%mod;h=rng.randrange(-3,8)
            for task in ('count','total','minimum','maximum'):
                cond=f'{a}*x+{b}<={h} and (3*x+{b})%{mod}=={res}'
                if task=='count':t=f'count(x,integers(-10,15),{cond})'
                elif task=='total':t=f'total(x,integers(-10,15),x**4-3*x+9,{cond})'
                else:t=f'{task}(x,integers(-10,15),3*x-1,{cond})'
                d,m,e,c,s,k=self.lower(t);plans=list(F.try_plans(e,c,s,k))
                if not plans:continue
                try:want=self.brute(d)
                except (ValueError,TypeError):continue
                try:v,_=F.execute(e,plans[0],k)
                except U.Unsupported:
                    self.assertIn(task,('minimum','maximum'));continue
                self.assertEqual(v,want,(t,v,want))
    def test_huge_progression(self):
        self.solve('count(x,integers(1,1000000000000),x%11==1 and x%7==3)','integer_fibre',12987012987)
        self.solve('total(x,integers(1,1000000),x**3+2*x,True)','integer_fibre',((1000000*1000001)//2)**2+1000000*1000001)
    def test_machine_fuzz(self):
        rng=random.Random(190)
        for j in range(15):
            n=rng.randrange(3,7);k=rng.randrange(1,n*3)
            for t in [f'count(q,sequences(integers(0,3),{n}),total(i,integers(0,{n-1}),q[i])=={k} and forall(i,integers(0,{n-2}),q[i]!=q[i+1]))',
                      f'total(q,sequences(integers(-1,1),{n}),total(i,integers(0,{n-1}),q[i]*q[i]),total(i,integers(0,{n-1}),q[i])<={k%3} and forall(i,integers(0,{n-2}),q[i]+q[i+1]!=2))']:
                d,m,e,c,s,k0=self.lower(t);p=D.Compile(e).build(c,s,k0);seq=D.order(p,m);v,_=D.Machine(p,m,seq).run()
                self.assertEqual(v,self.brute(d),(t,v));self.assertEqual(D.Machine(p,m,seq[::-1]).run()[0],v)
    def test_recurrence_tamper(self):
        d,r=self.solve('count(q,sequences(integers(0,2),16),total(i,integers(0,15),q[i])==13 and forall(i,integers(0,14),q[i]!=q[i+1]))','residual_statistic',6242)
        c=copy.deepcopy(r['certificate']);c['proof']['order'][0]=c['proof']['order'][1]
        with self.assertRaises(K.Invalid):S.verify(d,c,300000,time.monotonic()+10)
    def test_real_quadratic(self):
        d,r=self.solve('maximum(q,tuples(reals(-8,8),reals(-8,8)),2*q[0]+3*q[1],q[0]**2+q[1]**2<=49)','quadratic_identity','7*sqrt(13)')
        c=copy.deepcopy(r['certificate']);c['proof']['radicand']='1'
        with self.assertRaises(K.Invalid):S.verify(d,c,300000,time.monotonic()+10)
        # A bound without attainment does not authorize its claimed value.
        r=S.solve(self.query('maximum(q,tuples(reals(-1,1),reals(-1,1)),q[0]+q[1],q[0]**2+q[1]**2<=100)'))
        self.assertFalse(r.get('verified',False) and r.get('answer')=='10*sqrt(2)')
    def test_budget(self):
        r=S.solve(self.query('count(x,integers(0,100000000000),x%5==2)'),20)
        self.assertLessEqual(r.get('total_paid',0),20);self.assertFalse(r.get('verified'))
