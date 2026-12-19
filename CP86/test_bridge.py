import unittest
from collections import Counter
from bridge import Arena, supports, probes, observe, learn, decide, attempt, audit


class Tests(unittest.TestCase):
    def test_collective(self):
        f = frozenset
        self.assertEqual(supports(['AB','AC','ABC']),({f('AB'),f('AC')},{f('A'),f('BC')}))
        self.assertEqual(supports(['AB','AC','D'])[1],{f('AD'),f('BCD')})
        self.assertEqual(supports([]),(set(),set()))
        self.assertEqual(supports(['','A']),({f()},set()))

    def test_contrast(self):
        a = Arena()
        rows = [(88,True,False,517,720),(148,False,True,720,568)]
        for levels, expected in [(0,False),(2,True)]:
            count = Counter()
            q = probes(a,3,levels,count)
            self.assertEqual(any(observe(p,88,3,count)!=observe(p,148,3,count)
                                 for p in q),expected)
            tree = learn(a,3,rows,levels,3,count,[])
            b = Arena()
            restored = b.unpack(a.pack(tree))
            self.assertEqual(decide(restored,88,3,count)!=decide(restored,148,3,count),expected)
        with self.assertRaises(ValueError):
            observe(a.call('run-python'),88,3,Counter())

    def test_controls(self):
        for t,j,c in [(88,0,517),(148,1,568)]:
            p,w = attempt(3,t,j,720)
            self.assertEqual((audit(p,3),w),(t,c))
            self.assertIsNone(attempt(3,t,1-j,720)[0])

    def test_no_conflict(self):
        a = Arena()
        trace = []
        tree = learn(a,3,[(88,True,True,1,2)],2,3,Counter(),trace)
        self.assertEqual((tree.atom,trace),(0,[]))
