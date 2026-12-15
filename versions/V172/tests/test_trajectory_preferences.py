import unittest
from fractions import Fraction
from psolve import trajectory_preferences as A,typed_preferences as N,preference_learning as L
from test_state_preferences import lab
from v163_experiment import Runtime
class TrajectoryTests(unittest.TestCase):
    def setUp(self):
        self.a=(0,1,5,5);self.b=(1,2,5,5);self.x=(10,1,8,8,1,9,10,2);self.y=(10,1,8,8,8,2,10,2)
    def test_dimensional_grammar(self):
        a=('field',1);b=('field',2);c=('field',3)
        self.assertIsNone(A.dimension(('add',a,b)))
        self.assertIsNone(A.dimension(('sub',c,a)))
        self.assertEqual(A.dimension(('div',a,b)),(1,-1,0))
        self.assertTrue(len(A.action_grammar())<len(N.grammar()))
        with self.assertRaises(ValueError):A.name(None,('add',a,b))
    def test_independent_action_unit_scaling(self):
        rows=[(0,3,5,7),(1,2,4,9),(2,1,12,2)]
        new=[(r[0],3*r[1],7*r[2],11*r[3]) for r in rows]
        for e in A.action_grammar():
            self.assertEqual(sorted(range(3),key=lambda i:L.literal(e,rows[i])),sorted(range(3),key=lambda i:L.literal(e,new[i])))
    def test_cohort_rejected(self):
        data=[lab('a','p',self.x,self.a,self.b),lab('b','q',self.x,self.a,self.b),
              lab('c','r',self.y,self.b,self.a),lab('d','s',self.y,self.b,self.a)]
        z=A.learn(Runtime(),data)
        self.assertEqual(z['eligible_predicates'],0);self.assertIsNone(A.read_name(z['name'])[0])
    def test_within_case_and_validation(self):
        d=[lab('a','p',self.x,self.a,self.b),lab('b','q',self.x,self.a,self.b),
           lab('c','p',self.y,self.b,self.a),lab('d','q',self.y,self.b,self.a)]
        z=A.learn(Runtime(),d);self.assertIsNotNone(A.read_name(z['name'])[0])
        self.assertEqual(z['training_support']['crossing_cases'],['p','q'])
        self.assertTrue(A.validation_gate(z['name'],z['unconditional'],d)['accepted'])
        d2=[lab('e','r',self.x,self.a,self.b),lab('f','s',self.x,self.a,self.b)]
        self.assertFalse(A.validation_gate(z['name'],z['unconditional'],d2)['accepted'])
    def test_validation_tie_not_accepted(self):
        d=[lab('a','p',self.x,self.a,self.b),lab('b','q',self.x,self.a,self.b),
           lab('c','p',self.y,self.a,self.b),lab('d','q',self.y,self.a,self.b)]
        z=A.learn(Runtime(),d)
        self.assertIn('no_training_split',A.validation_gate(z['name'],z['unconditional'],d)['reasons'])
    def test_nominal_invariance(self):
        rt=Runtime();n=A.name(None,('div',('field',1),('field',2)))
        self.assertEqual(A.evaluate(rt,n,[self.a,self.b],self.x)[2],{0})
        self.assertEqual(A.evaluate(rt,n,[(17,*self.a[1:]),(-9,*self.b[1:])],self.x)[2],{17})
