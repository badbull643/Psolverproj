import unittest
from cp81_experiment import L,O,C,U,task,Invalid
import cp81_direction as D
import cp81_symbolic as S


class LaboratoryTests(unittest.TestCase):
    def setUp(self):
        self.m=U.Meter(3000000)
        self.a=O.Arena(self.m)
        self.lab=L.Lab(self.a,self.m)

    def test_coordinate_substitution(self):
        l=self.lab
        p=self.a.call('add',l.read(0),l.read(1))
        j=next(l.lift(p))
        inv=self.a.call('div',l.one,l.read(0))
        w=l.instantiate(j,inv)
        self.assertEqual(L.run(self.m,w,(2,2)),1)
        b=O.Arena()
        self.assertEqual(b.pack(b.unpack(self.a.pack(j))),self.a.pack(j))

    def test_recursive_acquisition(self):
        a,l=self.a,self.lab
        for i,s in enumerate(['17*x+53==138','1/(17*x+53)==1/1345',
                              '7+1/(11*x+17)==7+1/127']):
            t=task(a,s)
            r=l.solve(t)
            self.assertEqual(l.depth[a.unpack(r['program'])],i)
            C.replay(a,self.m,t,a.unpack(r['proof']))

    def test_frozen_inference(self):
        l=self.lab
        l.solve(task(self.a,'17*x+53==138'))
        before=(l.programs[:],l.generators[:],l.expense.copy(),l.outcomes.copy(),l.events[:])
        self.assertIsNotNone(l.solve(task(self.a,'1/(17*x+53)==1/1345'),False))
        self.assertEqual(before,(l.programs,l.generators,l.expense,l.outcomes,l.events))

    def test_nonmatching_root(self):
        l=self.lab
        r=l.solve(task(self.a,'17*x+53==138'))
        with self.assertRaises(Invalid):
            C.replay(self.a,self.m,task(self.a,'17*x+53==139'),self.a.unpack(r['proof']))

    def test_singular(self):
        self.assertIsNone(self.lab.solve(task(self.a,'1/x==1/41')))

    def test_backlog(self):
        roots=[task(self.a,z) for _,z in D.panel(15)]
        bid,parent,path,node=max(D.hypotheses(self.a,self.m,roots),key=lambda x:x[0])
        self.assertNotIn(D.ask(self.a,self.m,parent,path),roots)

    def test_budget(self):
        t=task(self.a,'8*x+1==92')
        self.m.cap=self.m.paid+100
        self.assertIsNone(self.lab.solve(t))
        self.assertFalse(self.lab.programs)
        self.assertEqual(self.m.paid,sum(self.m.count.values()))

    def test_wrong_symbolic_scope(self):
        a=self.a
        t=S.make(a,'order','LR',2)
        z=S.find(self.lab,t)
        with self.assertRaises(Invalid):
            C.replay(a,self.m,S.make(a,'membership','LR',2),a.unpack(z['proof']))


if __name__=='__main__':
    unittest.main()
