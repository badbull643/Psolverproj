"""V132 conservative indexing, terminal support, and ordinary selection."""
import copy,unittest
from dataclasses import replace
from itertools import product
from psolve import agenda as A,agenda_curriculum as C,dispatch as X,curriculum as U,definitions as D,procedures as V,terms as T,reasoning as R,proofopt as P,synthesis as Y
from psolve.evaluate import witness_term
from test_agenda import case,grammar,FAST
from test_planning import ctx
from dispatch_experiment import stress_defs,stress_tasks

class DispatchTests(unittest.TestCase):
    def test_rigid_index_never_rejects_unifier(self):
        a,b=map(T.var,'ab');m=T.Node(A.META,'hole',1,0);n=T.Node(A.META,'hole',2,0);label=T.Node(A.META,'label_hole',3,0)
        terms=(a,b,T.wrap(0),T.wrap(False),T.wrap('a'),m,n,a+b,m*n,a<=b,m<=m,m<=n,a<=a,m+1<=b,T.Node('named',label,m<=b),T.named('a',a<=b))
        ix=X.Index(X.counters())
        for i,t in enumerate(terms):ix.add(i,t)
        for q in terms:
            candidates=set(ix.ids(ix.match(q)))
            for i,t in enumerate(terms):
                if A.unify(q,t,{}) is not None:self.assertIn(i,candidates)
        self.assertNotIn(3,set(ix.ids(ix.match(T.wrap(0)))))
    def test_differential_controls(self):
        for name in ('hidden_middle','recursive_hidden_middle','wrong_middle','missing_sort','cycle','joint_shared','quantified_leaf'):
            c,ts,g=case(name);d=A.descriptor(c,ts,g,FAST);r=A.select(d)
            e=A.descriptor(c,ts,replace(g,context_dispatch=True),FAST);s=A.select(e)
            if r['bundle'] is not None:self.assertEqual(r['score'],s['score'],name)
            else:self.assertIsNone(s['bundle'],name)
            A.verify_report(e,s);self.assertEqual(T.fast(R.decode(s['query']))({}),s['score'])
            self.assertEqual(T.evaluate(R.decode(s['query']),{}),s['score'])
    def test_stress_and_guard(self):
        t,bad=stress_tasks(24);g=grammar(stress_defs(24),rules=())
        for task in (t,bad):
            reports=[A.select(A.descriptor(task.context,(task.target,),replace(g,context_dispatch=v),FAST)) for v in (False,True)]
            a,b=reports;self.assertEqual(a['score'],b['score'])
            self.assertLess(b['stats']['trials']+b['stats']['dispatch']['guard_trials'],a['stats']['trials'])
            self.assertEqual(b['stats']['dispatch']['static_pruned_definitions'],24)
    def test_no_future_internal_tag_assumed_terminal(self):
        a,b=map(D.hole,range(2))
        c=D.Contract((T.named('outer',T.named('inner',a<=b)),),(a<=b,))
        p=V.Procedure(1,(('unname',(0,),(),0),('unname',(1,),(),0)),(2,))
        q=D.GuardedDefinition.create(D.certify(c,p));x,y=map(T.var,'xy');target=x<=y
        g=replace(grammar((q,),rules=()),context_dispatch=True)
        s=A.agenda_space(A.descriptor(ctx((T.named('outer',T.named('inner',target)),),(target,)),(target,),g,FAST))
        self.assertIn('named',s.dispatcher.dynamic)
        self.assertIn('le',s.dispatcher.dynamic)
    def test_availability_and_direct(self):
        c,ts,g=case('hidden_middle');g=replace(g,context_dispatch=True)
        r=A.select(A.descriptor(c,ts,g,FAST,available=(0,)));self.assertIsNone(r['bundle'])
        x,y=map(T.var,'xy');t=x<=y;c=ctx((x+1<=y,),(t,))
        g=replace(grammar((),rules=()),plan_direct=True,context_dispatch=True)
        r=A.select(A.descriptor(c,(t,),g,FAST));self.assertIsNotNone(r['bundle'])
        A.verify_report(A.descriptor(c,(t,),g,FAST),r)
    def test_fail_open_guard(self):
        t,_=stress_tasks(0);g=replace(grammar(stress_defs(0),rules=()),context_dispatch=True)
        sp=A.Agenda(t.context,g,(t.target,),FAST)
        disp=X.Dispatcher(sp,A.rename,A.unify,A.resolve);disp.guard_budget=0
        child=A.Goal(A.rename(g.definitions[0].contract.inputs[0],1),1)
        self.assertTrue(disp.supported((child,),{}))
        self.assertEqual(disp.stats['guard_fallbacks'],1)
    def test_repeated_hole_joint_support(self):
        x,y,z=map(T.var,'xyz');t=x<=z
        g=replace(grammar((),rules=()),context_dispatch=True)
        sp=A.Agenda(ctx((T.named('a',x<=y),T.named('b',z<=y)),(t,)),g,(t,),FAST)
        d=sp.dispatcher;m=T.Node(A.META,'hole',1,0)
        goals=(A.Goal(T.named('a',x<=m),1),A.Goal(T.named('b',m<=y),1))
        self.assertFalse(d.supported(goals,{}));self.assertFalse(d.supported(goals,{}));self.assertGreater(d.stats['guard_cache_hits'],0)
    def test_mode_serialization_and_ablation(self):
        _,_,g=case('hidden_middle');self.assertNotIn('context_dispatch',g.to_data())
        g=replace(g,context_dispatch=True);self.assertEqual(Y.Grammar.from_data(g.to_data()).to_data(),g.to_data())
        for rule in ('context_dispatch','agenda','planning'):self.assertFalse(g.without(rule).context_dispatch)
        with self.assertRaises(ValueError):Y.Grammar(context_dispatch=True)
        self.assertFalse(U.forward_grammar(g).context_dispatch)
    def test_ordinary_portfolio_and_tamper(self):
        pos,neg=stress_tasks(0);defs=stress_defs(1);g=replace(grammar((),rules=()),context_dispatch=True)
        data=C.descriptor(g,defs,(pos,neg),FAST,capacity=1)
        r=C.select(data);self.assertTrue(C.verify(data,r,True))
        self.assertEqual(r['selected']['definitions'],[defs[0].name])
        q=R.decode(r['query']);self.assertTrue(R.same(T.fast(q)({}),T.evaluate(q,{})))
        self.assertTrue(R.same(witness_term(R.decode(r['witness_query']),{})['witness'],R.decode(r['witness'])))
        bad=copy.deepcopy(r);bad['records'][0]['metrics']['trials']+=1
        with self.assertRaises(ValueError):C.verify(data,bad)
        bad=copy.deepcopy(r);bad['records'][0]['evaluations'][0]['report']['stats']['trials']+=1
        bad['records'][0]['metrics']['trials']+=1
        with self.assertRaises(ValueError):C.verify(data,bad,True)
    def test_normal_synthesis_action(self):
        c,ts,g=case('recursive_hidden_middle');g=replace(g,context_dispatch=True)
        r=Y.synthesize(Y.Goal(c,'fact',ts[0]),{},g,max_depth=1)
        self.assertEqual(r.path,(('plan',0),));self.assertTrue(R.same(r.program.run(),ts[0]))
if __name__=='__main__':unittest.main()
