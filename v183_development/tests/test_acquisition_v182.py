import time,unittest
from psolve import acquisition_search as K,interface_search as I,growth as G
from test_joint_v181 import task
class Acquisition(unittest.TestCase):
    def test_reversible_shift_permutation(self):
        rows=[(x,y) for x in (-2,0,2) for y in (-1,1)]
        a=(('arg',0),('arg',1))
        b=(('op','add',('arg',1),('const','int',1)),('op','sub',('const','int',0),('arg',0)))
        m=I.Meter(10000,time.monotonic()+5)
        proof,paid=K.reversible(a,b,('int','int'),('int','int'),rows,m,10000)
        self.assertIsNotNone(proof);self.assertEqual(paid,m.paid)
        for row in rows:
            left=tuple(G.vector_eval(e,tuple((z,) for z in row),1)[0] for e in a)
            right=tuple(G.vector_eval(e,tuple((z,) for z in row),1)[0] for e in b)
            self.assertEqual(tuple(G.vector_eval(e,tuple((z,) for z in left),1)[0] for e in proof['forward']),right)
            self.assertEqual(tuple(G.vector_eval(e,tuple((z,) for z in right),1)[0] for e in proof['inverse']),left)
    def test_nonproof_not_equivalence(self):
        rows=[(x,) for x in (-2,0,2)]
        a=(('arg',0),);b=(('op','mul',('arg',0),('arg',0)),)
        m=I.Meter(10000,time.monotonic()+5)
        proof,paid=K.reversible(a,b,('int',),('int',),rows,m,10000)
        self.assertIsNone(proof);self.assertGreater(paid,0)
        proof,paid=K.reversible(a,b,('int',),('int',),rows,m,0)
        self.assertIsNone(proof);self.assertEqual(paid,0)
    def test_protected_budget_and_modes(self):
        for mode in K.NEW:
            t=task();r=K.solve(t,mode,5,30000)
            self.assertEqual(r['status'],'certified_cut',mode);self.assertLessEqual(r['paid'],30000)
            self.assertTrue(I.verify(t,r['certificate'])['strict'])
            self.assertTrue(all(e['kind']=='probe' and e['route']==0 for e in r['events'] if e['direct_before']<min(K.PREFIX,r['direct_target'])))
            r=K.solve(t,mode,5,500)
            self.assertLessEqual(r['paid'],500)
            if r['paid']==500 and r['status']=='unresolved':
                self.assertGreaterEqual(r['offers'][0]['trials'],r['direct_target'])
    def test_gate_exact_obstruction(self):
        from psolve import terms as T,reasoning as R
        t=task();t['alternative']=R.encode(T.wrap(True))
        for mode in K.NEW:self.assertEqual(K.solve(t,mode,5,30000)['status'],'certified_obstruction')
