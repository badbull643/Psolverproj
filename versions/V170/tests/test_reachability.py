import itertools,random,unittest
from psolve import reachability as X,projection as P,bound_composition as B,trajectory_preferences as A
from v163_experiment import Runtime
from fractions import Fraction
class ReachTests(unittest.TestCase):
 def setUp(self):
    self.c=A.name((('sub',('field',1),('field',3)),Fraction(-19,2)),('field',2),('div',('field',1),('field',2)))
    self.u=A.name(None,('div',('field',1),('field',2)))
 def test_guard_integer_boundary(self):
    self.assertEqual(X.requirement(self.c,self.u)['gap'],10)
    self.assertFalse(X.guard_possible(Runtime(),self.c,self.u,7,16)['possible'])
    self.assertTrue(X.guard_possible(Runtime(),self.c,self.u,7,17)['possible'])
 def test_unsupported_guard(self):
    with self.assertRaises(ValueError):X.requirement(self.u,self.c)
 def check_all(self,n,es):
    for m in range(1<<n):
        z=X.mask_ceiling(m,es);s=m
        while True:
            self.assertLessEqual(P._upper(s,tuple(e for e in es if e&s==e)),z['ceiling'])
            if s==0:break
            s=(s-1)&m
 def test_exhaustive_small_graphs(self):
    es=[(1<<i)|(1<<j) for i,j in itertools.combinations(range(4),2)]
    for k in range(1<<len(es)):
        self.check_all(4,B.normalized(4,(e for i,e in enumerate(es) if k>>i&1)))
 def test_mixed_hypergraph(self):
    r=random.Random(170)
    for _ in range(12):
        es=B.normalized(6,(sum(1<<i for i in v) for arity in (2,3,4) for v in itertools.combinations(range(6),arity) if r.random()<.18))
        self.check_all(6,es)
 def test_ceiling_and_invalid_witness(self):
    z=X.frontier_ceiling(6,(3,12,48),5,[31,47],4)
    self.assertGreaterEqual(z['ceiling'],4)
    with self.assertRaises(ValueError):X.frontier_ceiling(6,(3,12,48),3,[31],4)
 def test_exact_pair_bound(self):
    self.assertEqual(X.mask_ceiling(15,(3,12))['ceiling'],2)
 def test_mixed_provisional_can_increase(self):
    es=B.normalized(8,(129,144,19,38,49,74,88,148,152,176))
    parent=255;child=127
    self.assertEqual(P._upper(parent,es),5)
    self.assertEqual(P._upper(child,tuple(e for e in es if e&child==e)),6)
    self.assertGreaterEqual(X.mask_ceiling(parent,es)['ceiling'],6)
