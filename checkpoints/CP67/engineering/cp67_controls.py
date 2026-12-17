import unittest
from psolve import relational_discovery as D, universal_discovery as U, base_objects as O, scoped_proof as C, proof_rules as Q
from psolve.program_kernel import Invalid

def mission(s):return dict(schema='psolver-v185',kind='evaluate',parameters={},term=s)
SOURCE='exists(x,integers(0,100),(12*x+18)-(x-16)==958)'
TARGET='exists(x,integers(0,100),14*x+9==2*x+489)'
class Controls(unittest.TestCase):
    def test_projection_and_higher_order_reuse(self):
        b=D.Book();r=D.run(mission(SOURCE),b,500000,'exposed-source')
        self.assertEqual(r['status'],'certified');self.assertEqual(r['winner']['lane'],'relational')
        k=r['winner']['method'];d=b.defs[k];self.assertEqual(d['kind'],'method')
        self.assertIn("('arg', 0)",str(d['program']))
        r2=D.run(mission(TARGET),b,30000,'exposed-target')
        self.assertEqual(r2['status'],'certified');self.assertTrue(r2['winner']['inherited'])
        self.assertEqual(r2['winner']['method'],k)
        self.assertEqual(r2['winner']['value'],['int',40])
        a=O.Arena(U.Meter(100000));t=a.unpack(r2['task']);p=a.unpack(r2['proof'])
        self.assertTrue(C.replay(a,a.m,t,p))
        with self.assertRaises(Invalid):C.replay(a,a.m,t,Q.proof(a,t.args[0],'truth',(),()))
    def test_counterfactual_projection_is_not_proof(self):
        b=D.Book();D.run(mission(SOURCE),b,500000,'dev')
        r=D.run(mission('exists(x,integers(0,1),14*x+9==2*x+489)'),b,30000,'false')
        self.assertNotEqual(r['status'],'certified')
        self.assertEqual(sum(r['ledger'].values()),r['paid'])
    def test_program_callable(self):
        m=U.Meter(10000)
        f=U.Closure(1,D.app('mul',D.literal(7),D.arg(0)))
        self.assertEqual(D.execute(m,D.invoke(D.arg(0),D.arg(1)),(f,12),{}),84)
        with self.assertRaises(Invalid):D.execute(m,D.invoke(D.arg(0),D.arg(1)),(7,12),{})
    def test_target_join_and_projection_degeneracy(self):
        m=U.Meter(100000)
        rows=((12,3),(23,5),(34,7))
        bank=D.VectorBank(m,rows,(D.arg(0),D.arg(1)),{},target=(9,18,27))
        self.assertTrue(any(v==(9,18,27) for v,p in bank.stream()))
        with self.assertRaises(Invalid):D.projection_evidence(m,D.app('sub',D.arg(0),D.arg(0)),[(0,1,2),(1,3,4)],[1,2])
    def test_determinism_and_budget(self):
        a=D.run(mission(SOURCE),D.Book(),30000,'same')
        b=D.run(mission(SOURCE),D.Book(),30000,'same')
        self.assertEqual(a,b);self.assertLessEqual(a['paid'],30000)
        r=D.run(mission(SOURCE),D.Book(),100,'tiny')
        self.assertEqual(r['status'],'bounded');self.assertEqual(r['paid'],100)
    def test_undefined_probe(self):
        r=D.run(mission('exists(x,integers(0,100),x/0==5)'),D.Book(),10000,'undefined')
        self.assertNotEqual(r['status'],'certified');self.assertLessEqual(r['paid'],10000)
if __name__=='__main__':unittest.main()
