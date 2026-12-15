import unittest,sys
from fractions import Fraction
from psolve import shared_evaluator as E,evaluator_population as P,task_population as Q,terms as T,reasoning as R,compose_agenda as A

class SharedEvaluatorTests(unittest.TestCase):
    def check(self,term,envs,mode='shared',**kw):
        a=E.Evaluator(mode,**kw)
        for env in envs:
            expected=T.fast(term)(env);actual=a.evaluate(term,env)
            self.assertTrue(R.same(expected,actual),(term,env,expected,actual))
        return a
    def test_regions_across_changing_inputs(self):
        x=T.var('x');q=T.total(x,T.param('rows'),x[1]*x[1]+x[0],(x[0]+x[1])%3!=0)
        a=self.check(q,[{'rows':tuple((i,i+1) for i in range(30))},{'rows':tuple((i,i+1) for i in range(31))}])
        c=a.report()['counts'];self.assertGreater(c['cross_hits'],0);self.assertGreater(c['root_plan_hits'],0)
    def test_exact_types_and_observable_set_order(self):
        a=E.Evaluator();x=T.param('x')
        q=T.wrap((x,x+1))
        for v in (True,1,Fraction(1),True):
            self.assertTrue(R.same(a.evaluate(q,{'x':v}),T.fast(q)({'x':v})))
        # Equal mathematical sets may enumerate differently when hashes
        # collide. Observe their actual order in the evaluation identity.
        m=1+sys.hash_info.modulus
        s1=frozenset((1,m));s2=frozenset((m,1))
        self.assertEqual(s1,s2)
        if tuple(s1)!=tuple(s2):
            self.assertIsNot(a.values.intern(s1),a.values.intern(s2))
        v=T.var('v');term=T.maximum(v,T.param('S'),T.if_(v==1,True,1))
        for s in (s1,s2,s1):
            self.assertTrue(R.same(a.evaluate(term,{'S':s}),T.fast(term)({'S':s})))
    def test_raw_constant_observation(self):
        a=E.Evaluator();v=T.var('v');m=1+sys.hash_info.modulus
        for s in (frozenset((1,m)),frozenset((m,1))):
            q=T.maximum(v,T.wrap(s),T.if_(v==1,True,1))
            self.assertTrue(R.same(a.evaluate(q,{}),T.fast(q)({})))
        # Nested literal set: portable round-trip can reorder this too.
        for s in (frozenset((1,m)),frozenset((m,1))):
            q=T.maximum(v,T.wrap((s,))[0],T.if_(v==1,True,1))
            self.assertTrue(R.same(a.evaluate(q,{}),T.fast(q)({})))
    def test_lexical_scope_and_lazy(self):
        x,y=T.var('x'),T.var('y');p=T.param('x')
        q=T.total(x,T.integers(1,4),T.total(y,T.integers(1,x),T.if_(y==1,p+x,y*x)))
        self.check(q,[{'x':1},{'x':5},{'x':1}])
        # Shadowing the outer bound name in the inner body: inner domain
        # depends on outer x, inner score depends on inner x and param x.
        q=T.total(x,T.integers(1,4),T.total(x,T.integers(1,x),x+p))
        self.check(q,[{'x':2},{'x':3},{'x':2}])
        q=T.if_(T.param('ok'),T.wrap(7),T.wrap(1)//T.wrap(0))
        self.check(q,[{'ok':True},{'ok':True}])
        a=E.Evaluator()
        for _ in range(2):
            with self.assertRaises(ZeroDivisionError):a.evaluate(q,{'ok':False})
    def test_finite_domain_operators_and_caps(self):
        S,x=T.var('S'),T.var('x');N=T.param('N')
        q=T.maximum(S,T.subsets(T.integers(1,N)),T.card(S),T.forall(x,S,x%3!=0))
        for mode in ('shared','plan','root','recompute','all','coarse','coarse_plan'):
            self.check(q,[{'N':3},{'N':4},{'N':5},{'N':3}],mode)
        self.check(q,[{'N':3},{'N':4}],syntax_cap=0,value_cap=0,memo_cap=0,plan_cap=0)
        self.check(q,[{'N':3},{'N':4},{'N':5}],syntax_cap=32,value_cap=10,memo_cap=2,plan_cap=8)
        x=T.var('x');q=T.image(x,T.param('D'),T.wrap((x[0],x[1]+2)))
        self.check(q,[{'D':frozenset(((1,2),(3,4)))},{'D':frozenset(((1,2),(3,5)))},{'D':frozenset(((1,2),(3,4))) }])
    def test_opaque_mutable_and_unsupported_fallback(self):
        a=E.Evaluator();calls=[]
        q=T.opaque(lambda:(calls.append(1),len(calls))[1])
        self.assertEqual(a.evaluate(q,{}),1);self.assertEqual(a.evaluate(q,{}),2)
        xs=[1,2];q=T.card(T.param('x'))
        self.assertEqual(a.evaluate(q,{'x':xs}),2);xs.append(3);self.assertEqual(a.evaluate(q,{'x':xs}),3)
        x=T.var('x');q=T.exists(x,T.integers(None,None),x==2)
        self.assertEqual(a.evaluate(q,{}),T.fast(q)({}))
        self.assertGreaterEqual(a.report()['counts']['fallback'],5)
    def test_mutated_node_and_exact_syntax(self):
        a=E.Evaluator();q=T.param('x')+1
        self.assertEqual(a.evaluate(q,{'x':2}),3)
        q.args=(q.args[0],T.wrap(7))
        self.assertEqual(a.evaluate(q,{'x':2}),9)
        self.assertEqual(a.evaluate(T.param('x')+1,{'x':2}),3)
    def test_actual_task_state_and_emission(self):
        limits={'max_objects':32,'max_depth':3,'max_steps':64}
        p=P.runtime(limits,{})
        a=p.submit(Q.descriptor('term',T.wrap(7)))
        d=Q.descriptor('term',T.param('prior')+1,deps=(a,),options={'input_names':('prior',)})
        b=p.submit(d);self.assertEqual([r[Q.ID] for r in p.ready()], [a])
        p.step(a);self.assertEqual([r[Q.ID] for r in p.ready()], [b])
        p.records[a].status='pending';self.assertNotIn(b,[r[Q.ID] for r in p.ready()])
        p.records[a].status='done';p.step(b);self.assertEqual(p.records[b].public,8)
        x=T.var('x');spec=T.wrap(('term',Q.term_data(T.param('n')+1),T.wrap((T.wrap(('n',x)),)),(),(),frozenset(),1))
        e=p.submit(Q.descriptor('term',T.image(x,T.integers(1,4),spec),options={'emit':True}))
        p.step(e);ids=tuple(p.events[-1]['emitted']);p.advance(p.max_steps,scope=ids)
        self.assertEqual(sorted(p.records[i].public for i in ids),[2,3,4,5])
    def test_actual_lane_prefix(self):
        from v153_experiment import frozen153,fixed,V,make_contexts,read
        from v147_experiment import library
        from pathlib import Path
        f=frozen153();policy,name=fixed();g=f['groups'][0];f['task_templates']=True
        r=V.Population(make_contexts(g,f),tuple(f['arms']),f,library(),'round_robin',policy,name)
        self.assertEqual(r.advance(f['first_cap']),'trial_cutoff')
        old=read(Path('runs/v152_development/old_positive_templates.json'))
        self.assertEqual(A.canonical(r.steps),A.canonical(old['steps'][:old['phases'][0]['step_end']]))
        self.assertEqual(A.canonical(r.pop.events),A.canonical(old['events'][:len(r.pop.events)]))
if __name__=='__main__':unittest.main()
