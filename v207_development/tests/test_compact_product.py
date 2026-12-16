import itertools,json,random,time,unittest
from pathlib import Path
from psolve import base_objects as O,base_engine as B,residual_unified as U
from prototype import compact_product as C
def new(s):
    m=U.Meter(300000,time.monotonic()+15);a=O.Arena(m)
    t=B.mission_task(a,dict(schema='psolver-v185',kind='evaluate',parameters={},term=s))
    return m,a,t
class Compact(unittest.TestCase):
    def test_archived(self):
        p=Path(__file__).resolve().parents[1]
        source=json.loads((p/'diagnostics/recovered/v191_fresh_10.json').read_text())
        result=json.loads((p/'diagnostics/prototype_result.json').read_text())
        m=U.Meter(300000,time.monotonic()+15);a=O.Arena(m);t=B.mission_task(a,source['source_task'])
        self.assertEqual(C.check(a,t,a.unpack(result['certificate']),m),source['provenance']['answer'])
    def test_small_products_against_direct_reference(self):
        rng=random.Random(207)
        for j in range(20):
            lo=rng.randrange(-7,0);hi=rng.randrange(0,14);p=rng.randrange(1,5);r=rng.randrange(p)
            e=rng.randrange(0,5);f=rng.randrange(0,5)
            s=f'total(q,tuples(integers({lo},{hi}),integers(-3,5)),q[0]**{e}+2*q[1]**{f},q[0]%{p}=={r} and q[1]%3==1)'
            m,a,t=new(s);w=C.certificate(a,t,m,['progression','progression'])
            expected=sum(x**e+2*y**f for x in range(lo,hi+1) for y in range(-3,6) if x%p==r and y%3==1)
            self.assertEqual(C.check(a,t,w,m),expected)
    def test_sign_partitions(self):
        rng=random.Random(2071)
        for _ in range(100):
            p=[rng.randint(-7,7) for j in range(rng.randint(1,6))]
            lo,hi=rng.randint(-20,-1),rng.randint(1,20)
            m=U.Meter(300000,time.monotonic()+10)
            got=[]
            for l,h,z in C.signs(p,lo,hi,m):got.extend((k,z) for k in range(l,h+1))
            expected=[]
            for k in range(lo,hi+1):
                v=sum(c*k**j for j,c in enumerate(p));expected.append((k,(v>0)-(v<0)))
            self.assertEqual(got,expected)
    def test_crt_inconsistent(self):
        m,a,t=new('count(q,tuples(integers(-100,100),integers(0,2)),q[0]%2==0 and q[0]%4==3)')
        self.assertEqual(C.check(a,t,C.certificate(a,t,m,['progression','enumerate']),m),0)
    def test_complete_cover(self):
        m,a,t=new('count(q,tuples(integers(1,4),integers(1,5)),True)')
        cs=C.children(a,t,m);w=B.proof(a,t,'compact-product',a.seq(B.proof(a,cs.args[0],'compact-fibre',a.atom('progression'))))
        with self.assertRaises(B.Invalid):C.check(a,t,w,m)
    def test_wrong_component(self):
        m,a,t=new('count(q,tuples(integers(1,4),integers(1,5)),True)')
        w=C.certificate(a,t,m,['progression','progression']);ps=w.args[1].args[0]
        tampered=B.proof(a,t,'compact-product',a.seq(*reversed(ps.args)))
        with self.assertRaises(B.Invalid):C.check(a,t,tampered,m)
    def test_coupled_rejected(self):
        m,a,t=new('count(q,tuples(integers(1,4),integers(1,5)),q[0]<q[1])')
        with self.assertRaises(B.Invalid):C.certificate(a,t,m,['progression','progression'])
    def test_invalid_progression(self):
        m,a,t=new('count(q,tuples(integers(1,4),integers(1,5)),q[0]<2 or q[0]>3)')
        w=C.certificate(a,t,m,['progression','progression'])
        with self.assertRaises(B.Invalid):C.check(a,t,w,m)
    def test_cap(self):
        m,a,t=new('count(q,tuples(integers(1,1000000),integers(1,5)),True)')
        w=C.certificate(a,t,m,['enumerate','progression'])
        with self.assertRaises(U.Stop):C.check(a,t,w,m)
        self.assertLessEqual(m.paid,m.cap)
    def test_empty(self):
        m,a,t=new('total(q,tuples(integers(5,1),integers(1,5)),q[0]+q[1],True)')
        self.assertEqual(C.check(a,t,C.certificate(a,t,m,['progression','enumerate']),m),0)
    def test_foreign_root(self):
        m,a,t=new('count(q,tuples(integers(1,4),integers(1,5)),True)')
        w=C.certificate(a,t,m,['progression','progression'])
        t2=B.mission_task(a,dict(schema='psolver-v185',kind='evaluate',parameters={},term='count(q,tuples(integers(1,4),integers(1,6)),True)'))
        with self.assertRaises(B.Invalid):C.check(a,t2,w,m)
if __name__=='__main__':unittest.main()
