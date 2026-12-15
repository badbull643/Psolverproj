import copy,random,time,unittest
from psolve import strategy_engine as S,strategy_rules as R,base_engine as B,base_objects as O,base_ring as P,mission as M,residual_unified as U
def d(st):return M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters={},term=st))
class StrategyTests(unittest.TestCase):
    def solve_check(self,st,expected,**kwargs):
        q=d(st);r=S.solve(q,**kwargs)
        self.assertTrue(r['verified'],r);self.assertEqual(r['answer'],expected)
        self.assertEqual(S.verify(q,r['certificate'],300000,time.monotonic()+10)[0],expected)
        return r
    def test_random_affine_residue_restriction(self):
        rng=random.Random(193)
        for _ in range(24):
            l=rng.randint(-45,0);h=rng.randint(0,50);aa=rng.choice([i for i in range(-6,7) if i]);bb=rng.randint(-7,8);m=rng.randint(2,11);r=rng.randrange(m);a=rng.choice([-3,-1,1,4]);k=rng.randint(-15,15);omit=rng.randint(-8,8)
            st=f'total(i,integers({l},{h}),2*i**2-i,({aa}*i+{bb})%{m}=={r} and {a}*i<={k} and i!={omit})'
            expected=sum(2*i*i-i for i in range(l,h+1) if (aa*i+bb)%m==r and a*i<=k and i!=omit)
            self.solve_check(st,expected)
    def test_union_discovered_sequence(self):
        r=self.solve_check('total(i,integers(-100,100),i**2,(i%7==2 or i%5==1) and i!=1)',sum(i*i for i in range(-100,101) if (i%7==2 or i%5==1) and i!=1))
        self.assertGreater(r['B_stats']['strategy_steps'],5)
        self.assertGreater(r['B_stats']['strategy_edges'],r['B_stats']['strategy_steps'])
    def test_quantifiers(self):
        for st,expected in [('forall(i,integers(-100,100),i%2==0 or i%2==1)',True),('exists(i,integers(1,200),i%8==2 and i%4==3)',False),('forall(i,integers(4,3),i<0)',True),('exists(i,integers(4,3),i<0)',False),('forall(i,integers(1,100),i<100)',False)]:
            self.solve_check(st,expected)
    def test_context_macro_transfer_and_new_composition(self):
        en=S.Engine();a=en.a;q=d('total(i,integers(1,40),i**2,i%5==2 and i<=35)');en.solve(B.mission_task(a,q));lib=en.export_strategies()
        self.assertTrue(lib)
        st='total(i,integers(1,100),total(j,integers(-50,50),(i+j)**2,j%7==2 and j<=40),i%5==1)'
        r=self.solve_check(st,sum((i+j)**2 for i in range(1,101) if i%5==1 for j in range(-50,51) if j%7==2 and j<=40),strategies=lib)
        self.assertGreater(r['B_stats']['strategy_learned_uses'],0);self.assertGreater(r['B_stats']['strategy_context_macros'],0);self.assertGreater(r['B_stats']['strategy_steps'],2)
    def test_task_binding_and_invalid_rule(self):
        q=d('count(i,integers(1,200),i%7==3 and i>20)');r=S.solve(q)
        self.assertTrue(r['verified']);a=O.Arena();w=a.unpack(r['certificate']);t,b=O.need(w,'proof',2);p,np,rp,ep=O.need(b,'proof/strategy-evaluate',4)
        bad=S.step(a,'affine-restrict',(),0);w0=B.proof(a,t,'strategy-evaluate',bad,np,rp,ep)
        with self.assertRaises(B.Invalid):S.verify(q,a.pack(w0),300000,time.monotonic()+10)
        en=S.Engine();a=en.a;bad=S.step(a,'unknown',(),0)
        with self.assertRaises(U.Unsupported):en.solve(S.name_task(a,bad))
        self.assertFalse(S.solve(q,cap=1)['verified'])
    def test_no_capture_and_partial_guard(self):
        en=S.Engine();a=en.a;m=en.m
        # Nested binder of the same spelling shadows only its body, not its domain.
        t=B.mission_task(a,d('total(i,integers(1,20),total(i,integers(1,i),i,True),i%3==1)')).args[0]
        y=R.apply(a,t,'affine-residue',(),0,m)
        x,dom,body,g=y.args
        self.assertIs(body.args[2],P.var(a,'i'))
        self.assertIsNot(body.args[1].args[1],P.var(a,'i'))
        t=B.mission_task(a,d('total(i,integers(1,20),i,i%3==1 and 10//i>2)')).args[0]
        with self.assertRaises(B.Invalid):R.apply(a,t,'affine-residue',(),0,m)
if __name__=='__main__':unittest.main()
