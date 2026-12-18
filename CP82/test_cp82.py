import unittest
from cp82_experiment import O,C,U,L,Invalid,attempt,certify
from psolve.b_generations import Lineage,fill,select
from psolve.b_relations import Relations,identity
from psolve.b_inquiry import Inquiry


class GenerationTests(unittest.TestCase):
    def setUp(self):
        self.m=U.Meter(500000)
        self.a=O.Arena(self.m)
        self.s=Lineage(self.a,self.m,'full')
        self.x,self.y,self.one,self.two=self.s.atoms(2)
        self.add=lambda x,y:self.a.call('add',x,y)
        self.mul=lambda x,y:self.a.call('mul',x,y)

    def test_learn_selector_then_extend(self):
        s=self.s
        s.learn(self.mul(self.x,self.x),None)
        s.learn(self.mul(self.x,self.y),None)
        parent=s.rules[-1]
        s.learn(self.mul(self.x,self.add(self.x,self.one)),None)
        s.generation+=1
        s.learn(self.mul(self.x,self.add(self.x,self.two)),None)
        deep=s.rules[-1]
        self.assertIs(deep.args[0],parent)
        p=self.add(self.y,self.mul(self.y,self.two))
        pos=select(self.a,self.m,deep,p)
        self.assertEqual(pos,[(1,1)])
        self.assertIs(fill(self.a,self.m,p,pos,self.x),self.add(self.y,self.mul(self.y,self.x)))

    def test_checkpoint_restoration(self):
        self.s.learn(self.x,None)
        self.s.generation=4
        wire=self.s.snapshot()
        restored=Lineage.restore(O.Arena(self.m),self.m,wire)
        self.assertEqual(restored.snapshot(),wire)
        self.assertIsNot(restored.models[0],self.x)

    def test_counterexample_splits_alias(self):
        p,_,_,_,rejected=self.s.conjecture([(2,2,2),(3,3,3),(4,5,5)])
        self.assertIs(p,self.y)
        self.assertTrue(rejected)

    def test_conditional_identity(self):
        ratio=self.a.call('div',self.x,self.x)
        self.assertEqual(identity(self.m,ratio,self.one),[((1,0,1),)])
        self.assertIsNone(identity(self.m,self.x,self.one))

    def test_zero_denominator(self):
        bad=self.a.call('div',self.x,self.a.call('sub',self.x,self.x))
        with self.assertRaises(Invalid):
            identity(self.m,bad,self.one)

    def test_exact_replay(self):
        p=self.add(self.x,self.y)
        proof=certify(self.a,self.m,p,(3,4,7))
        from verify_cp82 import point
        with self.assertRaises(Invalid):
            point(self.a,self.m,p,(3,4,8),proof)

    def test_active_boundary(self):
        p=self.a.call('div',self.one,self.x)
        s=Inquiry(self.a,self.m,'full')
        query=s.inspect(p,[(1,1),(0,1)])
        self.assertEqual(self.a.value(query.args[0]),(0,1))

    def test_state_not_changed_by_evaluation_clone(self):
        self.s.learn(self.mul(self.x,self.x),None)
        w=self.s.snapshot()
        s=Relations.restore(O.Arena(self.m),self.m,w)
        attempt(s,dict(name='a',train=[(3,9),(4,16),(7,49)]),False)
        self.assertEqual(w,self.s.snapshot())
