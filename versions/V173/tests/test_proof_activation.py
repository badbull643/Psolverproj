import copy,unittest
from psolve import proof_activation as G,compose_agenda as A,reasoning as R
from v145_experiment import frozen,ctx,library,registry

class ProofActivationTests(unittest.TestCase):
    def setUp(self):
        self.f=frozen();self.cs=[ctx(r,self.f) for r in self.f['groups'][0]['rows']]
        lib=library()
        self.p=G.DelayedPortfolio(self.cs,{a:(lambda a=a:registry(a,lib)) for a in self.f['arms']},self.f,self.f['pause_policy'])
    def test_unknown_activates_without_opening_or_resetting(self):
        p=self.p;a=p.alloc;state=a.state[0]
        self.assertEqual(p.decide()['state'],'unknown')
        self.assertTrue(p.activation['activate']);self.assertEqual(p.arms,tuple(self.f['arms']))
        self.assertIs(p.alloc,a);self.assertIs(a.state[0],state);self.assertFalse(p.lanes)
        with self.assertRaises(ValueError):p.decide()
    def test_probe_and_checked_family(self):
        p=self.p;p.advance(128,force=True)
        self.assertIsNotNone(p.alloc.best)
        lane=p.lanes[0];ledger=p.checked;state=p.alloc.state[0]
        z=p.decide()
        self.assertEqual(z['state'],'exact_family');self.assertFalse(z['activate'])
        self.assertEqual(p.arms,('primitive',));self.assertIs(p.lanes[0],lane);self.assertIs(p.checked,ledger)
        self.assertIs(p.alloc.state[0],state)
        self.assertTrue(all(d['exact_family'] for d in z['diagnostics']))
        p.advance(256,force=True);self.assertEqual(p.alloc.spent,256);self.assertIs(p.lanes[0],lane)
    def test_control_activates_even_after_checked_family(self):
        p=self.p;p.advance(128,force=True);state=p.alloc.state[0];lane=p.lanes[0]
        self.assertTrue(p.decide(control=True)['activate'])
        self.assertIs(p.lanes[0],lane);self.assertIs(p.alloc.state[0],state);self.assertEqual(p.alloc.spent,128)
    def test_tampered_proof_rejected(self):
        p=self.p;p.advance(128,force=True)
        pid=A.distill(self.cs[0],R.decode(p.alloc.best['expanded']))['name']
        c=p.checked[pid]['checks'][0]['certificate']
        c=copy.deepcopy(c);c['signature'][2]=not c['signature'][2]
        with self.assertRaises(ValueError):G.extremal(c)
    def test_context_mismatch_rejected(self):
        p=self.p;p.advance(128,force=True)
        with self.assertRaises(ValueError):G.assess(self.cs[::-1],p.alloc.best,p.checked)

if __name__=='__main__':unittest.main()
