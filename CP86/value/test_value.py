import unittest
from collections import Counter
from learner import fit, select
from induction import Arena, term, abstract, bind, expand, induce, questions
from study import learn_gate



class Value(unittest.TestCase):
    def test_abstract(self):
        a = Arena()
        p = term(a,((0,1),(0,1)))
        shape,args = abstract(a,p,1)
        self.assertEqual(len(args),1)
        self.assertIs(bind(a,shape,args),p)
        with self.assertRaises(ValueError):
            bind(a,shape,())

    def test_recurrence(self):
        a = Arena()
        demos = [(10,((0,1),2)),(20,((2,0),1))]
        m = Counter()
        self.assertFalse(induce(a,demos[:1]*2,m))
        r,_ = induce(a,demos,m)[0]
        frames = a.seq(a.seq(a.atom(2)),a.seq(a.atom(1)))
        self.assertIs(expand(a,r,a.atom(0),frames,m),term(a,((0,1),2)))
        with self.assertRaises(ValueError):
            expand(a,r,a.atom(0),a.seq(a.seq()),m)
        trace = {}
        pool = questions(a,4,demos,m,trace)
        self.assertGreater(len(pool),5)
        self.assertTrue(any(x[2]>1 for x in trace['accepted']))

    def test_economics(self):
        rows = [(0,True,True,2,70,100),(15,True,True,80,2,100)]
        a = Arena()
        old,log = fit(a,rows,'wins',0)
        self.assertEqual(log['fit'],{})
        self.assertIsNone(old.op)
        p,log = fit(a,rows,'priced',0)
        self.assertEqual([select(p,t,0)[0] for t in (0,15)],[0,1])
        tiny = [(0,True,True,2,3,100),(15,True,True,3,2,100)]
        self.assertIsNone(fit(a,tiny,'priced',0)[0].op)
        alias = [(0,*r[1:]) for r in rows]
        self.assertIsNone(fit(a,alias,'priced',0)[0].op)

    def test_self_application(self):
        a = Arena()
        outcomes = lambda t,j,c: ('ok',2 if j==t else 80,None)
        p,log = learn_gate(a,(a.atom(0),a.atom(1)),[0,1],[0,1],0,100,outcomes)
        restored = Arena().unpack(a.pack(p))
        self.assertEqual([select(restored,t,0)[:2] for t in [0,1]],[(0,0),(1,1)])
        self.assertTrue(log['decisions'])
