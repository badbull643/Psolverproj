import unittest
from psolve import typed_preferences as N, preference_learning as L
from v163_experiment import Runtime

def label(a,b):
    return dict(winner=a,loser=b,winner_outcome=[0,2],loser_outcome=[1,1],gap_loss=1,work_loss=0)

class TypedTests(unittest.TestCase):
    def test_grammar_checks_nominal_use(self):
        self.assertFalse(N.check(('neg',('mul',('field',0),('field',0))))['ok'])
        self.assertTrue(N.check(('div',('field',1),('field',2)))['ok'])
        self.assertTrue(all(0 not in N.check(e)['fields'] for e in N.grammar()))
        with self.assertRaises(ValueError):N.make_name((('field',0),))
    def test_set_choice_and_relabel(self):
        name=N.make_name((('neg',('field',1)),))
        rt=Runtime();rows=((-2,1,1,1),(0,5,1,1),(7,5,1,1))
        _,a=N.choose(rt,name,rows);self.assertEqual(a,{0,7})
        ids={-2:17,0:5,7:-99}
        _,b=N.choose(rt,name,[(ids[r[0]],*r[1:]) for r in rows])
        self.assertEqual(b,{ids[x] for x in a})
    def test_missing_information(self):
        a,b=(0,3,1,2),(1,3,1,2)
        r=N.learn(Runtime(),[label(a,b)])
        self.assertEqual(r['missing_information']['indistinguishable_pairs'],[0])
        self.assertEqual(r['score'][:4],[1,0,1,1])
        self.assertEqual(r['tied_pairs'],[0])
    def test_cycle(self):
        pairs=[((0,1,1,1),(1,2,1,1),1,0),((0,2,1,1),(1,3,1,1),1,0),
               ((0,3,1,1),(1,1,1,1),1,0)]
        self.assertEqual(N.missing_information(pairs)['cycle'],[0,1,2])
    def test_weight_ties(self):
        a,b=(0,1,1,1),(1,1,1,1)
        self.assertEqual(N.loss((('field',1),),[(a,b,2,0)]),(2,0,1,1))
    def test_name_tampering(self):
        n=N.make_name((('field',1),));n['name']='fake'
        with self.assertRaises(ValueError):N.read_name(n)
    def test_no_labels(self):
        self.assertIsNone(N.learn(Runtime(),[])['name'])
