import copy,time,unittest
from psolve import ordered_polynomial as G,ordered_engine as E,mission as M,base_engine as B,base_objects as O,residual_unified as U,program_kernel as K
def case(s,**p):return M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters=p,term=s))
def meter():return U.Meter(300000,time.monotonic()+15)
def fixture():
    return case('maximum(q,tuples(reals(L,H),reals(L,H)),A*q[I]+B*q[J],q[I]**P+q[J]**P<=C and D*q[I]**P+q[J]**P<=E)',L=-4,H=4,A=6,B=4,P=2,C=2,D=2,E=3,I=0,J=1)
class Ordered(unittest.TestCase):
    def test_derived_not_supplied_combination(self):
        m=meter();q=G.Context(fixture(),m)
        for p in [('square',),('assumption',)]:
            with self.assertRaises(U.Unsupported):G.synthesize(q,(1,1),p,m)
        rows=G.synthesize(q,(1,1),('assumption','square'),m)
        self.assertEqual(G.verify(q,(1,1),rows,m),10)
        self.assertEqual(set(x['kind'] for x in rows),{'assumption','square'})
        bad=copy.deepcopy(rows);bad[0]['weight']+=1
        with self.assertRaises(K.Invalid):G.verify(q,(1,1),bad,m)
        bad=copy.deepcopy(rows);bad[0]['weight']=-1
        with self.assertRaises(K.Invalid):G.verify(q,(1,1),bad,m)
        bad=copy.deepcopy(rows);bad[0]['sign']=1
        with self.assertRaises(K.Invalid):G.verify(q,(1,1),bad,m)
        with self.assertRaises(U.Unsupported):G.verify(q,(3,3),rows,m)
    def test_nonlinear_objective_without_special_gate(self):
        d=case('maximum(x,reals(L,H),C-(x-A)**P,True)',L=-5,H=5,C=13,A=2,P=4)
        m=meter();q=G.Context(d,m);rows=G.synthesize(q,(2,),('square',),m)
        self.assertEqual(G.verify(q,(2,),rows,m),13)
    def test_cross_term_square(self):
        d=case('minimum(q,tuples(reals(L,H),reals(L,H)),(q[I]+q[J]-C)**P+(q[J]-D)**P,True)',L=-5,H=5,I=0,J=1,C=1,D=2,P=2)
        m=meter();q=G.Context(d,m);rows=G.synthesize(q,(-1,2),('square',),m)
        self.assertEqual(G.verify(q,(-1,2),rows,m),0)
    def test_arbitrary_guard_degree(self):
        d=case('maximum(x,reals(L,H),x**P,x**P<=C)',L=-4,H=4,P=4,C=16)
        m=meter();q=G.Context(d,m);rows=G.synthesize(q,(2,),('assumption',),m)
        self.assertEqual(G.verify(q,(2,),rows,m),16)
    def test_exact_B_and_generated_library(self):
        d=fixture();e=E.Engine(300000,15);t=B.mission_task(e.a,d)
        _,p=e.subtask(E.attainment(e.a,t));w=B.proof(e.a,t,'ordered-evaluate',p)
        self.assertEqual(E.verify(d,e.a.pack(w),300000,time.monotonic()+15)[0],10)
        lib=list(e.discovered.values());self.assertTrue(lib)
        self.assertEqual(lib[0]['plan'],['assumption','square'])
        # New task differs in parameters; learned plan is proposal only.
        d2=fixture();d2['parameters']['A']=12;d2['parameters']['B']=8
        e2=E.Engine(300000,15,plan_library=lib,mode='reuse-only')
        t2=B.mission_task(e2.a,d2);v,_=e2.subtask(E.attainment(e2.a,t2));self.assertEqual(e2.a.value(v),20)
        self.assertEqual(e2.ordered_stats['library_hit'],1)
        self.assertNotIn('ordered_plan_construct',e2.m.count)
    def test_removed_has_no_capability(self):
        e=E.Engine(300000,15,mode='removed');t=B.mission_task(e.a,fixture())
        with self.assertRaises(U.Unsupported):e.subtask(E.attainment(e.a,t))
if __name__=='__main__':unittest.main()
