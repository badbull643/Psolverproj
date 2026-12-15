import unittest
from v149_diagnostics import *
class TaskOpportunityTests(unittest.TestCase):
    def setUp(self):self.f=frozen();self.a=read(ROOT/'acquisition.json')
    def test_class_run_objectives(self):
        fr=O.frame(('a','a','b','a','c'),(('a',False),('b',True)))
        results={(view,x[2]):x[3] for view,x in O.classes(fr)}
        self.assertEqual(results['class',False],frozenset(((0,0),(1,0),(3,0))))
        self.assertEqual(results['leading',False],frozenset(((0,0),(1,0))))
        self.assertEqual(results['trailing',False],frozenset())
    def test_disjoint_counterfactual(self):
        q=[dict(key='a',known=(('a',False),),new=False,outcome=False,transitions=2) for _ in range(7)]
        self.assertEqual(O.disjoint_savings(q,4,3),dict(savings=10,groups=2,rows=7,lengths={4:1,3:1}))
    def test_small_model(self):
        result=exhaustive(self.a['objectives'],4)
        self.assertEqual(result['counts'],{'class':764,'leading':764,'trailing':764})
    def test_live_population(self):
        z=generic(self.a['objectives'],self.f)
        found={x['view']:x['value'] for x in z['queries'] if x['flag']}
        self.assertEqual(found,{'class':47,'leading':8,'trailing':36})
    def test_economics_symbolic(self):
        z=symbolic_policy(self.a,self.f)
        self.assertEqual([x['selected'] for x in z['decisions']],[None,None,'leading','leading'])
    def test_name_minimum(self):
        self.assertIsNone(self.a['objectives']['class']['name'])
        self.assertTrue(self.a['objectives']['leading']['name'])
        self.assertTrue(self.a['objectives']['trailing']['name'])
if __name__=='__main__':unittest.main()
