import unittest
from fractions import Fraction
from psolve import state_preferences as A,preference_learning as L
from v163_experiment import Runtime
def lab(s,case,x,a,b):
    return dict(signature=s,case=case,state=x,winner=a,loser=b,winner_outcome=[0,1],loser_outcome=[1,1],gap_loss=1,work_loss=0)
class StateTests(unittest.TestCase):
    def test_split_and_constant_control(self):
        a,b=(0,1,5,5),(1,2,5,5);x=(10,1,8,8,1,9,10,2);y=(10,1,8,8,8,2,10,2)
        data=[lab('a','p',x,a,b),lab('b','q',x,a,b),lab('c','p',y,b,a),lab('d','q',y,b,a)]
        z=A.learn(Runtime(),data)
        self.assertEqual(z['score'][:4],[0,0,0,0]);self.assertGreater(z['unconditional_score'][0],0)
        self.assertIsNotNone(A.read_name(z['name'])[0])
        rt=Runtime();self.assertEqual(A.evaluate(rt,z['name'],[a,b],x)[2],{0});self.assertEqual(A.evaluate(rt,z['name'],[a,b],y)[2],{1})
        self.assertEqual(A.evaluate(rt,z['name'],[(17,*a[1:]),(-9,*b[1:])],x)[2],{17})
    def test_constant_when_no_gain(self):
        a,b=(0,1,5,5),(1,2,5,5);x=(10,1,8,8,1,9,10,2);y=(10,1,8,8,8,2,10,2)
        data=[lab('a','p',x,a,b),lab('b','q',x,a,b),lab('c','p',y,a,b),lab('d','q',y,a,b)]
        self.assertIsNone(A.read_name(A.learn(Runtime(),data)['name'])[0])
    def test_collision(self):
        a,b=(0,1,5,5),(1,2,5,5);x=(10,1,8,8,1,9,10,2)
        d=[lab('a','p',x,a,b),lab('b','q',x,b,a)]
        self.assertEqual(A.collisions(d),[[0,1]])
    def test_no_single_case_branch(self):
        a,b=(0,1,5,5),(1,2,5,5);x=(10,1,8,8,1,9,10,2);y=(10,1,8,8,8,2,10,2)
        z=A.learn(Runtime(),[lab('a','p',x,a,b),lab('b','q',y,b,a)])
        self.assertEqual(z['eligible_predicates'],0);self.assertIsNone(A.read_name(z['name'])[0])
    def test_tamper(self):
        n=A.name(None,('field',1));n['name']='fake'
        with self.assertRaises(ValueError):A.read_name(n)
    def test_invalid_state(self):
        with self.assertRaises(ValueError):A.validate_state((10,9,8,8,1,9,10,2))
