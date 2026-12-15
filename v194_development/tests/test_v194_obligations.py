import random,time,unittest
from psolve import obligation_engine as V,obligation_rules as R,base_engine as B,base_objects as O,base_ring as P,mission as M,residual_unified as U

def task(st):return M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters={},term=st))

class ObligationTests(unittest.TestCase):
    def test_exposed_recovery(self):
        d=task('count(q,tuples(integers(-200,200),integers(-200,200)),q[0]**2+3*q[1]**2==1092 and q[0]+q[1]>=0)')
        r=V.solve(d)
        self.assertTrue(r['verified'],r);self.assertEqual(r['answer'],12)
        self.assertGreater(r['B_stats']['chosen_restrictions'],0)
        self.assertGreater(r['B_stats']['evidence_opened-obligation'],0)
        self.assertEqual(V.verify(d,r['certificate'],300000,time.monotonic()+10)[0],12)
    def test_random_exact_coverage(self):
        rng=random.Random(194)
        for _ in range(60):
            aa,bb,cc,dd,ee=[rng.randint(-5,5) for _ in range(5)]
            aa=aa or 1;bb=bb or -1
            op=rng.choice(['==','<=','<'])
            st=f'count(q,tuples(integers(-8,9),integers(-7,6)),{aa}*q[0]**2+{bb}*q[1]**2+{cc}*q[0]*q[1]+{dd}*q[0] {op} {ee})'
            en=V.Engine();a=en.a;m=en.m;x=B.mission_task(a,task(st)).args[0]
            pairs=[(i,j) for i in range(-8,10) for j in range(-7,7) if {'==':lambda z:z==ee,'<=':lambda z:z<=ee,'<':lambda z:z<ee}[op](aa*i*i+bb*j*j+cc*i*j+dd*i)]
            for k in (0,1):
                v,p=en.solve(V.support(a,x,k,0));lo,hi=a.value(v)
                self.assertTrue(all(lo<=q[k]<=hi for q in pairs))
                self.assertIs(en.checker.check(V.support(a,x,k,0),p),v)
    def test_tamper_interval(self):
        en=V.Engine();a=en.a
        x=B.mission_task(a,task('count(q,tuples(integers(-30,30),integers(-30,30)),q[0]**2+q[1]**2==25)')).args[0]
        t=V.support(a,x,0,0);v,w=en.solve(t)
        self.assertEqual(a.value(v),(-5,5))
        with self.assertRaises(B.Invalid):en.checker.check(t,B.proof(a,t,'necessary-interval',a.datum((-4,4))))
        with self.assertRaises(B.Invalid):en.checker.check(t,B.proof(a,t,'necessary-interval',a.datum((-31,31))))
        with self.assertRaises(B.Invalid):en.checker.check(V.support(a,x,1,0),w)
    def test_empty_and_strict(self):
        en=V.Engine();a=en.a
        for st,expected in [('count(i,integers(-100,100),i**2<9)',(-2,2)),('count(i,integers(-100,100),i**2<0)',(-100,-101)),('count(i,integers(-50,50),-i**2>=-4)',(-2,2)),('count(i,integers(-50,50),i**3<=-8)',(-50,-2))]:
            x=B.mission_task(a,task(st)).args[0]
            v,_=en.solve(V.support(a,x,0,0));self.assertEqual(a.value(v),expected)
    def test_partial_guard_and_forall_not_restricted(self):
        en=V.Engine();a=en.a
        for st in ('count(i,integers(-5,5),i**2<=9 and 10//i>0)','forall(i,integers(-5,5),i**2<=9)','count(q,tuples(integers(-5,5),integers(-5,5)),q[2]==1)'):
            x=B.mission_task(a,task(st)).args[0]
            with self.assertRaises(B.Invalid):R.parts(a,x,en.m)
    def test_affine_reconstruction_without_v193_search(self):
        # Exposed ablation: same effect as affine carrier clipping, not
        # reconstruction of the original implementation or all affine laws.
        d=task('count(i,integers(-1000,1000),3*i+4<=10 and i>=-2)')
        r=V.solve(d,mode='no-strategy')
        self.assertTrue(r['verified'],r);self.assertEqual(r['answer'],5)
        self.assertGreater(r['B_stats']['chosen_restrictions'],0)
        self.assertEqual(V.verify(d,r['certificate'],300000,time.monotonic()+10)[0],5)
    def test_task_binding(self):
        d=task('count(q,tuples(integers(-200,200),integers(-200,200)),q[0]**2+3*q[1]**2==1092 and q[0]+q[1]>=0)')
        r=V.solve(d);a=O.Arena();w=a.unpack(r['certificate']);t,p=O.need(w,'proof',2);rp,ep=O.need(p,'proof/refined-evaluate',2)
        bad=B.proof(a,t,'refined-evaluate',rp,rp)
        with self.assertRaises(B.Invalid):V.verify(d,a.pack(bad),300000,time.monotonic()+10)

if __name__=='__main__':unittest.main()
