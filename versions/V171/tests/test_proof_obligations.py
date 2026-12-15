import unittest
from psolve import proof_obligations as O,bound_composition as B,evidence_allocation as E,recursive_bounds as D,costed_bounds as C
from v163_experiment import Runtime
from v168_experiment import names
class ProofObligations(unittest.TestCase):
    def test_interval(self):
        r=Runtime();self.assertEqual(O.goals(r,3,5)['required'],[(0,4),(1,4)])
        self.assertEqual(O.goals(r,4,4)['required'],[])
    def test_components(self):
        self.assertEqual(O.components(6,(5,20,10))[0],((0,2,4),(1,3),(5,)))
    def test_recovery(self):
        for es in [(),(3,5,6),(7,12),(1,6)]:
            p=B.local_pattern(4,es);B.check_pattern(p);m,_=O.table_witness(p['table'])
            self.assertEqual(E.witness_certificate(4,es,m)['lower'],p['table'][-1])
    def test_exact_reuse(self):
        ns=names();c=O.Controller(Runtime(),ns['V166'],ns['V163'],D.Budget(),C.Cost(10000))
        cert=D.drain(c.optimize(tuple(range(6)),(9,18,36),100))
        v=E.verify(6,(9,18,36),cert);self.assertEqual((v['lower'],v['upper']),(3,3))
        self.assertEqual(c.component_trace['unique_patterns'],1)
        self.assertEqual(c.usage['table_entries'],4)
    def test_budget(self):
        ns=names();c=O.Controller(Runtime(),ns['V166'],ns['V163'],D.Budget(table_entries=0),C.Cost(0))
        cert=D.drain(c.optimize(tuple(range(6)),(9,18,36),0))
        self.assertEqual(E.verify(6,(9,18,36),cert)['upper'],6)
        self.assertEqual(c.component_trace['reason'],'budget_or_catalog')
    def test_cover_envelope(self):
        ns=names();c=O.Controller(Runtime(),ns['V166'],ns['V163'],D.Budget(),C.Cost(10000))
        cover=(1,(((0,1),1,(3,)),((2,3),1,(3,))))
        self.assertEqual(O.cover_plan(cover,c,1)['status'],'excluded')
        p=O.cover_plan(cover,c,2);self.assertEqual((p['status'],p['entries']),('guaranteed',4))
if __name__=='__main__':unittest.main()
