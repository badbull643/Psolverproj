import unittest,sys
from fractions import Fraction
from psolve import region_learning as L,shared_evaluator as E,terms as T,task_population as Q,reasoning as R,region_population as LP

class RegionLearningTests(unittest.TestCase):
    def terms(self):
        x,k=T.var('x'),T.var('k')
        region=T.total(k,T.integers(1,T.param('N')),((k*x[1]+k*k)%31),k%3!=0)
        q=T.image(x,T.param('rows'),T.wrap((x[0],region)))
        r=T.total(x,T.param('rows'),region)
        return region,q,r
    def record(self,t):return L.name_record(Q.term_data(t))
    def test_exact_syntax_dependencies_and_name_validation(self):
        region,q,r=self.terms()
        name=self.record(region)
        self.assertEqual(name[2:],(('x',),('N',)))
        self.assertEqual(L.check_name(name),name)
        with self.assertRaises(ValueError):L.check_name((name[0],name[1],(),name[3]))
        with self.assertRaises(ValueError):L.check_name(('false_name',*name[1:]))
        x=T.var('x');q=T.total(x,T.integers(1,3),T.total(x,T.integers(1,x),x+T.param('x')))
        self.assertEqual(self.record(q)[2:],((),('x',)))
    def test_selection_ordinary_tasks_rank_conflict_capacity(self):
        region,q,r=self.terms();a,b,c=map(self.record,(region,q,r))
        z=self.record(T.param('k')+1)
        rows=((a[0],10,10,8,1000,100,1200,4,2),
              (b[0],4,4,2,900,100,1000,4,2),
              (c[0],4,4,0,0,100,1000,4,4),
              (z[0],4,4,3,500,100,600,4,1))
        names={n[0]:n for n in (a,b,c,z)}
        for cap,expected in ((0,()),(1,(a,)),(2,tuple(sorted((a,z)))),(4,tuple(sorted((a,z))))):
            chosen,d=L.select(rows,names,cap)
            self.assertEqual(chosen,expected)
            self.assertEqual(len(d['events']),2)
            self.assertEqual(d['work'],{'term':2})
            self.assertEqual(R.decode(d['names']),expected)
            self.assertIn((a[0],b[0]),R.decode(d['conflicts']))
            self.assertEqual(L.select(rows,names,cap)[1]['events'],d['events'])
    def test_recurrence_typed_actual_inputs_not_equal_outputs(self):
        x=T.param('x');q=T.if_(x==1,T.wrap(5),T.wrap(5));p=L.Profile()
        for v in (True,1,Fraction(1),True):
            self.assertEqual(p.evaluate(q,{'x':v}),5)
        rows,names=p.evidence()
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0][L.COMPUTED],4)
        self.assertEqual(rows[0][L.REPEATS],1)
        self.assertEqual(rows[0][L.KEYS],3)
    def test_unique_observations_select_no_names(self):
        x=T.param('x');q=x*x+1;p=L.Profile()
        for i in range(8):p.evaluate(q,{'x':i})
        r,n=p.evidence();chosen,decision=L.select(r,n)
        self.assertEqual(chosen,());self.assertEqual(decision['selected'],[])
        e=L.Selected(chosen)
        for i in range(8):self.assertEqual(e.evaluate(q,{'x':i}),i*i+1)
        self.assertEqual(e.counts['unmatched'],8)
        self.assertEqual(len(e.memo),0)
    def test_selected_region_transfers_across_consumers(self):
        region,q,r=self.terms();e=L.Selected((self.record(region),))
        for t,rows in ((q,((0,2),(1,3))),(r,((0,2),(1,3),(2,7))),(q,((0,2),(2,7)))):
            env={'rows':rows,'N':80}
            self.assertTrue(R.same(e.evaluate(t,env),T.fast(t)(env)))
        self.assertGreater(e.counts['cross_hits'],0)
        self.assertTrue(all(e.syntax.resolve(ref)==Q.term_data(region) for ref,keys in e.memo))
        env={'rows':((0,2),(1,3)),'N':81}
        self.assertTrue(R.same(e.evaluate(q,env),T.fast(q)(env)))
        self.assertTrue(R.same(e.evaluate(r,env),T.fast(r)(env)))
    def test_capacity_and_unsupported(self):
        region,q,r=self.terms();p=L.Profile(evidence_cap=0,key_cap=0)
        env={'N':10,'rows':((0,2),)}
        self.assertTrue(R.same(p.evaluate(q,env),T.fast(q)(env)))
        self.assertEqual(p.evidence(),((),{}))
        n=self.record(region)
        for limits in ({'syntax_cap':0,'value_cap':0,'plan_cap':0,'memo_cap':0},{'memo_cap':1,'value_cap':16}):
            e=L.Selected((n,),**limits)
            self.assertTrue(R.same(e.evaluate(q,env),T.fast(q)(env)))
        e=L.Selected((n,));a=[]
        opaque=T.opaque(lambda:(a.append(1),len(a))[1])
        self.assertEqual(e.evaluate(opaque,{}),1);self.assertEqual(e.evaluate(opaque,{}),2)
        x=T.var('x');v=T.maximum(x,T.param('S'),T.if_(x==1,True,1))
        m=1+sys.hash_info.modulus;e=L.Selected((self.record(v),))
        for s in (frozenset((1,m)),frozenset((m,1))):
            self.assertTrue(R.same(e.evaluate(v,{'S':s}),T.fast(v)({'S':s})))
    def test_failed_evaluation_not_evidence(self):
        x=T.param('x');q=T.wrap(7)//x;p=L.Profile()
        for _ in range(2):
            with self.assertRaises(ZeroDivisionError):p.evaluate(q,{'x':0})
        rows,_=p.evidence();self.assertEqual(rows[0][L.COMPUTED],0)
        self.assertEqual(rows[0][L.REPEATS],0);self.assertEqual(len(p.seen),0)
    def test_adaptive_task_phase_actual_dispatch(self):
        p=LP.runtime({'max_objects':16,'max_depth':2,'max_steps':16},{},evaluate_ready=False,learn_limits={'warmup':3})
        for i in range(8):
            task=p.submit(Q.descriptor('term',T.param('x')+2,env={'x':i}));p.step(task)
            self.assertEqual(p.records[task].public,i+2)
        r=p.evaluator.report();self.assertEqual(r['calls'],8)
        self.assertEqual(r['selection']['selected'],[])
        self.assertEqual(len(p.events),8);self.assertEqual(len(r['selection']['events']),2)
        self.assertEqual(r['active']['counts']['unmatched'],5)
    def test_local_recurrence_not_cross_evidence(self):
        r,k=T.var('r'),T.var('k')
        # Inner region depends on x (same parameter for every iteration),
        # not r. Profile local cache can hit, but no prior invocation.
        inner=T.total(k,T.integers(1,100),k*T.param('x'))
        q=T.total(r,T.integers(1,8),inner)
        p=L.Profile();self.assertEqual(p.evaluate(q,{'x':2}),80800)
        rows,_=p.evidence();self.assertTrue(all(x[L.REPEATS]==0 for x in rows))
        self.assertGreater(p.counts['local_hits'],0)
if __name__=='__main__':unittest.main()
