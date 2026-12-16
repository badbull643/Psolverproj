import time,unittest
from fractions import Fraction as F
from psolve import recursive_engine as E,square_objects as X,base_engine as B,base_objects as O,base_ring as P,mission_engine as M,program_kernel as K,residual_unified as U
class Recursive(unittest.TestCase):
    def engine(self,**kw):return E.Engine(300000,15,**kw)
    def term(self,en,monomials,n=2):
        a=en.a;s=X.scoped(a,n);vs=X.variables(a,s)
        return P.render(a,{tuple(v for v,k in zip(vs,p) for _ in range(k)):F(c) for p,c in monomials.items()}),s
    def test_mixed_degree_recursive(self):
        e=self.engine();a=e.a
        # (x-y)^4 + x² + y², no fixed degree/factor branch
        p,s=self.term(e,{(4,0):1,(3,1):-4,(2,2):6,(1,3):-4,(0,4):1,(2,0):1,(0,2):1})
        t=X.square_task(a,p,s);v,w=e.subtask(t)
        self.assertIs(v,a.atom(True));self.assertEqual(e.recursive_stats['square_steps'],3)
        m=U.Meter(300000,time.monotonic()+20);ar=O.Arena(m);pr=ar.unpack(a.pack(w));tt=pr.args[0];self.assertIs(E.Checker(ar,m).check(tt,pr),ar.atom(True))
    def test_true_leading_obstruction_limited(self):
        e=self.engine();a=e.a;p,s=self.term(e,{(3,0):1,(0,2):1})
        v,w=e.subtask(X.leading_task(a,p,s));self.assertIs(v,a.atom(False))
        self.assertIs(e.checker.check(w.args[0],w),a.atom(False))
        with self.assertRaises(U.Unsupported):e.subtask(X.square_task(a,p,s))
    def test_checked_coefficient_matrix(self):
        e=self.engine();a=e.a;t=X.fit_task(a,((2,1),(1,3)),(4,7),(0,1))
        v,w=e.subtask(t);self.assertEqual(a.value(v),(F(1),F(2)))
        bad=B.proof(a,t,'nonnegative-linear',a.datum((F(2),F(1))))
        with self.assertRaises(K.Invalid):e.checker.check(t,bad)
    def test_wrong_equality_and_foreign_residual(self):
        e=self.engine();a=e.a;p,s=self.term(e,{(2,0):1,(0,2):1});t=X.square_task(a,p,s);_,w=e.subtask(t)
        cp,ep=w.args[1].args;bad=B.proof(a,t,'square-step',cp,cp)
        with self.assertRaises(K.Invalid):e.checker.check(t,bad)
        z=P.const(a,0);_,zero=e.subtask(X.square_task(a,z,s));bad=B.proof(a,t,'square-step',zero,ep)
        with self.assertRaises(K.Invalid):e.checker.check(t,bad)
    def test_ablation_no_nonzero_squares(self):
        e=self.engine(mode='no-recursion');p,s=self.term(e,{(2,0):1})
        with self.assertRaises(U.Unsupported):e.subtask(X.square_task(e.a,p,s))
    def test_mined_wrapper_only(self):
        lib=M.read('square_library.json');e=self.engine(mode='mined-only',square_library=lib)
        p,s=self.term(e,{(4,0):1,(3,1):4,(2,2):6,(1,3):4,(0,4):1,(2,0):2,(0,2):3})
        t=X.square_task(e.a,p,s);v,w=e.subtask(t);self.assertTrue(e.a.value(v))
        self.assertEqual(e.recursive_stats['mined_wrapper_hits'],e.recursive_stats['square_steps'])
        self.assertGreater(e.recursive_stats['square_steps'],1)
if __name__=='__main__':unittest.main()
