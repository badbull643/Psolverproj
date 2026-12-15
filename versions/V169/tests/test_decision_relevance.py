import unittest
from pathlib import Path
from psolve import decision_relevance as I, trajectory_preferences as A
from v163_experiment import Runtime
from v168_experiment import read
from fractions import Fraction
class RelevanceTests(unittest.TestCase):
 def setUp(self):
    self.p=read('runs/v163_development/frozen_policy.json')
    self.n=A.name((('field',1),Fraction(5)),('field',2),('div',('field',1),('field',2)))
    self.u=A.name(None,('div',('field',1),('field',2)))
    self.f=dict(index=0,band=0,rows=[[3,8,2,10],[4,1,4,10]],state=[20,4,15,15,0,100,100,2],chosen=3)
 def test_real_disagreement(self):
    q=I.inspect(Runtime(),self.n,self.u,self.p,self.f)
    self.assertTrue(q['disagreement']);self.assertEqual(I.request(self.f,q,'target'),dict(pair=[3,4],forks=[4],direct=True))
 def test_shared_branch(self):
    f=dict(self.f,state=[20,8,15,15,0,100,100,2]);q=I.inspect(Runtime(),self.n,self.u,self.p,f)
    self.assertFalse(q['disagreement'])
    with self.assertRaises(ValueError):I.request(f,q,'target')
    self.assertEqual(I.request(f,q,'band')['pair'],[4,3])
 def test_different_set_same_dispatch(self):
    c=A.name(None,('field',2));u=A.name(None,('field',3))
    f=dict(self.f,rows=[[3,1,2,7],[4,1,3,7]])
    q=I.inspect(Runtime(),c,u,self.p,f)
    self.assertNotEqual(q['candidate']['best'],q['uniform']['best'])
    # Test same-dispatch meaning independently of which inherited prior wins.
    self.assertEqual(q['disagreement'],q['candidate']['chosen']!=q['uniform']['chosen'])
 def test_schedule(self):
    qs=[dict(index=0,band=0,disagreement=False),dict(index=1,band=0,disagreement=True),dict(index=2,band=1,disagreement=True)]
    self.assertEqual([q['index'] for q in I.select(Runtime(),qs,'target')],[1,2])
    self.assertEqual([q['index'] for q in I.select(Runtime(),qs,'band')],[0,2])
 def test_stopping_direction_neutral(self):
    rs=[dict(case=k,direct=True,strict=True,winner='candidate' if i%2 else 'uniform') for i,k in enumerate(['a','b','a','b'])]
    self.assertTrue(I.enough(rs,['a','b']));self.assertFalse(I.enough(rs,['a']));self.assertFalse(I.enough(rs[:3],['a','b']))
 def test_no_half_purchase(self):
    f=dict(self.f,rows=self.f['rows']+[[9,20,3,10]],chosen=9)
    q=I.inspect(Runtime(),self.n,self.u,self.p,f)
    self.assertEqual(I.request(f,q,'target')['forks'],[3,4])
