import unittest,time
from fractions import Fraction as F
from psolve import support_program as G,support_engine as S,base_objects as O,base_engine as B,mission as M,program_kernel as K,residual_unified as U
def case(s,**p):return M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters=p,term=s))
def fixture():
    # Exposed development case, two-dimensional intersection; a rational
    # optimum at (1,1), both unequal quadratic constraints active.
    return case('maximum(q,tuples(reals(L,H),reals(L,H)),A*q[I]+B*q[J],q[I]**P+q[J]**P<=C and D*q[I]**P+q[J]**P<=E)',L=-4,H=4,A=6,B=4,P=2,C=2,D=2,E=3,I=0,J=1)
class Support(unittest.TestCase):
    def test_rectangular_dual_and_wrong_witness(self):
        d=fixture();m=U.Meter(300000,time.monotonic()+20);q=G.compile(d,m)
        xs=[(ids,mu) for ids,mu in G.multipliers(q,(G.sp.Integer(1),G.sp.Integer(1)),m)]
        self.assertTrue(xs);ids,mu=xs[-1];self.assertEqual(G.verify(q,(1,1),ids,mu,m),10)
        with self.assertRaises(K.Invalid):G.verify(q,(1,1),ids,[0]*len(mu),m)
        with self.assertRaises(U.Unsupported):G.verify(q,(3,3),ids,mu,m)
    def test_construct_support_through_B(self):
        d=fixture();e=S.Engine(300000,15);t=B.mission_task(e.a,d)
        v,p=e.subtask(S.build_task(e.a,t));self.assertEqual(e.a.value(v),10)
        w=B.proof(e.a,t,'support-evaluate',p);self.assertEqual(e.a.value(e.checker.check(t,w)),10)
        self.assertEqual(S.verify(d,e.a.pack(w),300000,time.monotonic()+20)[0],10)
    def test_underdetermined_primal_active_set(self):
        # Two active gradients in three dimensions; need not enumerate a
        # square set of active constraints or add a fictitious equality.
        d=case('maximum(q,tuples(reals(L,H),reals(L,H),reals(L,H)),A*q[I]+B*q[J]+C*q[K],q[I]**P+q[J]**P+q[K]**P<=D and E*q[I]**P+q[J]**P+q[K]**P<=F)',L=-4,H=4,I=0,J=1,K=2,A=6,B=4,C=4,P=2,D=3,E=2,F=4)
        m=U.Meter(300000,time.monotonic()+20);q=G.compile(d,m)
        ids,mu=next(G.multipliers(q,(G.sp.Integer(1),)*3,m));self.assertEqual(len(ids),2)
        self.assertEqual(G.verify(q,(1,1,1),ids,mu,m),14)
    def test_nonpositive_combination_rejects(self):
        d=case('maximum(q,tuples(reals(L,H),reals(L,H)),A*q[I]+B*q[J],-q[I]**P+q[J]**P<=C and q[I]**P-q[J]**P<=C)',L=-4,H=4,A=-2,B=2,P=2,C=0,I=0,J=1)
        q=G.compile(d,U.Meter(300000,time.monotonic()+20))
        # At (1,1) first guard has stationarity but an indefinite Hessian.
        with self.assertRaises(U.Unsupported):G.verify(q,(1,1),[4],[1],q.m)
if __name__=='__main__':unittest.main()
