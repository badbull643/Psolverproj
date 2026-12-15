import unittest,copy
from v148_diagnostics import *
class TaskNameTests(unittest.TestCase):
    def setUp(self):self.f=frozen();self.name=frozen_name()
    def test_exact_named_expansion(self):
        z=read(ROOT/'learned_name.json');reg=N.Names((self.name,));expr=R.decode(z['search']['expression'])
        self.assertEqual(reg.expand((self.name['name'],*self.name['bindings'])),expr)
        self.assertEqual(R.encode(N.named_query(self.name)),z['query'])
        for a in R.decode(z['examples']):self.assertEqual(N.evaluate(expr,a),a[3])
    def test_invalid_name(self):
        bad=copy.deepcopy(self.name);bad['body']['actions']+=1
        with self.assertRaises(ValueError):N.Names((bad,))
        bad=copy.deepcopy(self.name);bad['bindings'].reverse()
        with self.assertRaises(ValueError):N.named_query(bad)
    def test_all_small_ordered_relations(self):
        self.assertGreater(exhaustive(self.name,4)['count'],500)
    def test_transfer_live_task_population(self):
        self.assertEqual(live(self.name,self.f)['consumer_value'],8)
if __name__=='__main__':unittest.main()
