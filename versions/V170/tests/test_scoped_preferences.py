import unittest
from psolve import scoped_preferences as S
from v163_experiment import Runtime
def lab(k,a,b,s):
    return S.annotate(dict(winner=a,loser=b,signature=s,winner_outcome=[0,2],loser_outcome=[1,1],gap_loss=1,work_loss=0),k)
class ScopedTests(unittest.TestCase):
    def test_contextual_support(self):
        a,b=(0,1,1,8),(-2,0,1,9)
        data=[lab('source_probe',a,b,'s1'),lab('source_probe',a,b,'s2')]
        n=S.learn(Runtime(),data)['name'];r=Runtime()
        _,best,u=S.evaluate(r,n,'source_probe',S.offers([a,b],{'kind':'source_probe'}))
        self.assertEqual(best,{0});self.assertFalse(u)
        _,best,u=S.evaluate(r,n,'joint_evidence',S.offers([a,b],{'kind':'joint_evidence'}))
        self.assertEqual(best,{0,-2});self.assertEqual(len(u),1)
    def test_repeated_pair_not_independent_state(self):
        a,b=(0,1,1,8),(-2,0,1,9)
        d=lab('source_probe',a,b,'same');n=S.learn(Runtime(),[d,d])['name']
        rows=S.offers([a,b],{'kind':'source_probe'})
        self.assertEqual(S.evaluate(Runtime(),n,'source_probe',rows)[1],{0,-2})
        self.assertEqual(S.evaluate(Runtime(),n,'source_probe',rows,False)[1],{0})
    def test_relabel(self):
        a,b=(0,1,1,8),(-2,0,1,9)
        n=S.learn(Runtime(),[lab('source_probe',a,b,'a'),lab('source_probe',a,b,'b')])['name']
        rows=S.offers([a,b],{'kind':'source_probe'})
        rr=[(55,*rows[0][1:]),(-99,*rows[1][1:])]
        self.assertEqual(S.evaluate(Runtime(),n,'source_probe',rr)[1],{55})
    def test_role_tampering(self):
        d=lab('source_probe',(0,1,1,8),(-2,0,1,9),'s');d['winner_role']='defer'
        with self.assertRaises(ValueError):S.learn(Runtime(),[d])
    def test_unknown_context_has_no_policy(self):
        n=S.learn(Runtime(),[])['name'];rows=S.offers([(-1,1,1,8),(0,3,1,7)],{'kind':'conflict'})
        self.assertEqual(S.evaluate(Runtime(),n,'conflict',rows)[1],{-1,0})
    def test_partial_support(self):
        a,b,c=(-1,1,1,8),(-2,2,1,8),(0,3,1,7)
        n=S.learn(Runtime(),[lab('joint_evidence',b,a,'a'),lab('joint_evidence',b,a,'b')])['name']
        _,best,u=S.evaluate(Runtime(),n,'joint_evidence',S.offers([a,b,c],{'kind':'joint_evidence'}))
        self.assertEqual(best,{-2,0});self.assertEqual(len(u),2)
