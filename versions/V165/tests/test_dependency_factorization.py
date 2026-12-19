import unittest,sys
from fractions import Fraction
from psolve import dependency_factorization as D,factor_learning as F,region_learning as L,shared_evaluator as E,terms as T,task_population as Q,reasoning as R,factor_population as FP

class DependencyFactorTests(unittest.TestCase):
    def certificate(self,t):
        c,e=D.discover(t);self.assertIsNotNone(c);self.assertEqual(D.replay(c,e),c);return c
    def selected(self,*terms):
        return F.Selected(tuple(L.name_record(Q.term_data(t)) for t in terms),tuple(self.certificate(t) for t in terms))
    def parity(self,e,q,env):
        self.assertTrue(R.same(e.evaluate(q,env),T.fast(q)(env)))
    def test_nested_projection_prefix_cover(self):
        x=T.param('x');q=T.card(x[0])+x[0][1]+x[2][0]
        c=self.certificate(q)
        self.assertEqual({s[1:] for s in c[2]},{('param','x',(0,)),('param','x',(2,0))})
        self.assertEqual(D.project(D.plan(c),(((1,5),8,(7,2)),)),((1,5),7))
    def test_full_read_dominates_and_dynamic_index(self):
        x,i=T.param('x'),T.param('i')
        self.assertEqual(D.discover(T.card(x)+x[0]),(None,None))
        self.assertEqual(D.discover(x[i]+x[0]),(None,None))
        c=self.certificate(x[1][i]+x[1][0])
        self.assertEqual({s[1:] for s in c[2]},{('param','x',(1,)),('param','i',())})
    def test_scope_shadow_and_parameter_same_name(self):
        x=T.var('x');p=T.param('x')
        q=T.total(x,T.integers(1,x[0]),T.total(x,T.integers(1,x),x+p[1]))
        c=self.certificate(q)
        self.assertEqual({s[1:] for s in c[2]},{('var','x',(0,)),('param','x',(1,))})
        e=self.selected(q)
        for v in ((3,4,0),(3,4,9),(4,4,9)):self.parity(e,q,{'x':v})
        self.assertGreater(e.factor_counts['projected_cross_hits'],0)
    def test_exact_reconstruction_rejects_forged_path_and_body(self):
        q=T.param('x')[1]+3;c=self.certificate(q)
        _,w,slots,body=c
        s=slots[0];badslots=((s[0],s[1],s[2],(0,)),)
        with self.assertRaises(ValueError):D.check(('dependency_factor_'+Q.digest((w,badslots,body)),w,badslots,body))
        badbody=Q.term_data(T.var(s[0])+4)
        with self.assertRaises(ValueError):D.check(('dependency_factor_'+Q.digest((w,slots,badbody)),w,slots,badbody))
        with self.assertRaises(ValueError):F.Selected((),(c,))
    def test_same_projected_values_changed_metadata_and_relevant_fields(self):
        x=T.param('x');q=x[1]*x[1]+x[2][0];e=self.selected(q)
        for row in ((0,3,(5,0)),(1,3,(5,999)),(2,4,(5,999)),(3,3,(6,0))):
            self.parity(e,q,{'x':row})
        self.assertEqual(e.factor_counts['projected_cross_hits'],1)
    def test_distinct_source_regions_never_share_value(self):
        x=T.param('x');q=x[1]+1;r=x[1]*3;e=self.selected(q,r)
        for t in (q,r,q,r):self.parity(e,t,{'x':(99,4)})
        self.assertEqual(e.factor_counts['projected_cross_hits'],2)
    def test_lazy_invalid_index_guard_and_real_exception(self):
        x=T.param('x');q=T.if_(x[0],100//x[1],0);e=self.selected(q)
        for row in ((False,), (False,), (False,0,1), (False,0,2), (True,2,0),(True,2,1)):
            self.parity(e,q,{'x':row})
        for row,err in (((True,),IndexError),((True,0),ZeroDivisionError)):
            for _ in range(2):
                with self.assertRaises(err):e.evaluate(q,{'x':row})
        self.assertGreaterEqual(e.factor_counts['guard_fallback'],4)
        self.assertGreater(e.factor_counts['projected_cross_hits'],0)
        self.assertEqual({k[1][0] for k in e.memo},{'full','projected'})
    def test_non_tuple_index_and_negative_path(self):
        x=T.param('x');q=x[-1];e=self.selected(q)
        for row in (('a','b'),('c','b'),('c','d'),'ab','cb','cd'):
            self.parity(e,q,{'x':row})
        self.assertEqual(e.factor_counts['projected_cross_hits'],1)
        self.assertEqual(e.factor_counts['guard_fallback'],3)
        # bool indexing is allowed in T, but not factored by the grammar.
        self.assertEqual(D.discover(x[True]),(None,None))
    def test_typed_projected_values_and_observational_set_order(self):
        x=T.param('x');q=T.wrap((x[0],x[0]+1));e=self.selected(q)
        for v in (True,1,Fraction(1),True):self.parity(e,q,{'x':(v,0)})
        self.assertEqual(e.factor_counts['projected_cross_hits'],1)
        k=T.var('k');q=T.maximum(k,x[0],T.if_(k==1,True,1));e=self.selected(q)
        m=1+sys.hash_info.modulus
        for s in (frozenset((1,m)),frozenset((m,1)),frozenset((1,m))):self.parity(e,q,{'x':(s,0)})
    def test_caps_unsupported_and_mutable_fallback(self):
        x=T.param('x');q=x[0]+x[1]
        self.assertEqual(D.discover(q,max_paths=1),(None,None))
        self.assertEqual(D.discover(q,max_nodes=1),(None,None))
        self.assertEqual(D.discover(T.opaque(lambda a:a,x)),(None,None))
        p=F.Profile(factor_cap=0)
        for i in range(4):self.parity(p,q,{'x':(i,1)})
        self.assertFalse(p.factor_records)
        e=F.Selected((L.name_record(Q.term_data(q)),),(self.certificate(q),),value_cap=0)
        self.parity(e,q,{'x':(2,3)})
        e=self.selected(q);a=[2,4];self.parity(e,q,{'x':a});a[0]=8;self.parity(e,q,{'x':a})
    def test_profile_recurrence_actual_projected_keys(self):
        r,k=T.var('r'),T.var('k');score=T.total(k,T.integers(1,128),k*r[1])
        q=T.image(r,T.param('rows'),T.wrap((r[0],score)));p=F.Profile()
        for n in range(4):self.parity(p,q,{'rows':tuple((n*100+i,i) for i in range(8))})
        rows,names=p.evidence();rid=L.name_record(Q.term_data(score))[0]
        a=next(x for x in rows if x[0]==rid);self.assertEqual(a[L.REPEATS],24)
        self.assertEqual(p.factor_counts['projected_repeats'],24)
        self.assertIn(Q.term_data(score),p.factor_records)
    def test_actual_task_path_and_frozen_replay(self):
        p=FP.runtime({'max_objects':16,'max_depth':2,'max_steps':16},{},evaluate_ready=False,learn_limits={'warmup':3})
        x=T.param('x');q=x[0]+1
        for i in range(8):
            t=p.submit(Q.descriptor('term',q,env={'x':(i,i+9)}));p.step(t);self.assertEqual(p.records[t].public,i+1)
        d=p.evaluator.report();F.replay(d)
        self.assertEqual(d['selection']['selected'],[]);self.assertEqual(len(p.events),8)
    def test_generated_input_domain_free_scope(self):
        r,k=T.var('r'),T.var('k')
        q=T.total(k,T.integers(1,r[1]),k*r[2]);e=self.selected(q)
        for row in ((0,5,7),(1,5,7),(2,6,7)):
            self.parity(e,q,{'r':row})
        self.assertEqual(e.factor_counts['projected_cross_hits'],1)
if __name__=='__main__':unittest.main()
