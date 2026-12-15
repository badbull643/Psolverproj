"""V133 finite contextual policy selection and bounded checked fallback."""
import copy,json,unittest
from dataclasses import replace
from psolve import strategy as Q,agenda as A,definitions as D,reasoning as R,terms as T,synthesis as Y,proofopt as P,curriculum as U
from psolve.evaluate import witness_term
from test_agenda import case,grammar,FAST,transitivity
from test_planning import ctx
from strategy_experiment import task

def g0():return replace(grammar((transitivity(),)),context_dispatch=True,plan_direct=True)
class StrategyTests(unittest.TestCase):
    def test_reserved_fallback_after_no_plan(self):
        t=task('named_chain','test');g=g0();p=Q.make_policy(g,(),default='direct')
        r=Q.run(t,g,p,FAST);self.assertEqual(len(r['attempts']),2)
        self.assertEqual(r['attempts'][0]['report']['status'],'no_plan_in_grammar')
        self.assertIsNotNone(r['bundle']);self.assertTrue(Q.verify_run(t,g,p,FAST,r,True))
        self.assertTrue(R.same(P.verify_bundle(r['bundle']),t.targets))
        pilot=r['attempts'][0];used=Q.charges([pilot]);conservative=dict(trials=max(used['trials'],used['guard_trials']),states=used['generated'],nodes=used['archive_nodes'],leaf_trials=used['leaf_trials'])
        for cap in Q.CAPS:
            self.assertEqual(conservative[cap]+json.loads(r['attempts'][1]['descriptor'])['limits'][cap],getattr(FAST,cap))
        bad=copy.deepcopy(r);bad['attempts'].pop()
        with self.assertRaises(ValueError):Q.verify_run(t,g,p,FAST,bad)
    def test_tiny_limits_full_and_open(self):
        g=g0();t=task('named_chain','tight');p=Q.make_policy(g,(),default='direct')
        lim=replace(FAST,trials=1)
        r=Q.run(t,g,p,lim);self.assertEqual([a['mode'] for a in r['attempts']],['full'])
        self.assertEqual(r['status'],'unresolved_budget');self.assertIsNone(r['bundle'])
        self.assertEqual(Q.metrics([r])['objective_probes'],2*lim.trials+lim.leaf_trials)
        Q.verify_run(t,g,p,lim,r)
    def test_unseen_context_and_no_label_leak(self):
        g=g0();a=task('named_leaf','one');b=task('named_leaf','two');c=task('raw_chain','one')
        for f in Q.FEATURES:self.assertEqual(Q.key(a,f),Q.key(b,f))
        p=Q.make_policy(g,(),'roots','full',((Q.key(a,'roots'),'leaf'),))
        self.assertEqual(Q.choose(b,p)[0],'leaf');self.assertEqual(Q.choose(c,p)[0],'full')
    def test_available_roots(self):
        g=g0();t=replace(task('named_chain','unavailable'),available=(0,),positive=False)
        p=Q.make_policy(g,(),default='leaf');r=Q.run(t,g,p,FAST)
        self.assertIsNone(r['bundle']);self.assertEqual(len(r['attempts']),2);Q.verify_run(t,g,p,FAST,r,True)
    def test_policy_serialization_and_foreign_library(self):
        g=g0();p=Q.make_policy(g,(),default='direct');adapt=replace(g,adaptive_policy=Q.canonical(p))
        self.assertEqual(Y.Grammar.from_data(adapt.to_data()).to_data(),adapt.to_data())
        self.assertFalse(adapt.without('context_dispatch').adaptive_policy)
        self.assertFalse(U.forward_grammar(adapt).adaptive_policy)
        with self.assertRaises(ValueError):replace(adapt,definitions=())
        with self.assertRaises(ValueError):replace(adapt,adaptive_policy=Q.canonical(dict(p,default='arbitrary_python')))
        with self.assertRaises(ValueError):replace(adapt,adaptive_policy=Q.canonical(dict(p,optional=['unknown'])))
    def test_ordinary_policy_minimum_and_tamper(self):
        g=g0();tr=tuple(task(n,p) for n in ('named_leaf','raw_chain') for p in ('train1','train2'))
        val=tuple(task(n,'valid') for n in ('named_leaf','raw_chain'))
        data=Q.descriptor(g,(),tr,val,FAST);r=Q.select(data);self.assertTrue(Q.verify(data,r,True))
        query=R.decode(r['query']);self.assertTrue(R.same(T.fast(query)({}),T.evaluate(query,{})))
        self.assertTrue(R.same(witness_term(R.decode(r['witness_query']),{})['witness'],R.decode(r['witness'])))
        with self.assertRaises(ValueError):Q.descriptor(g,(),tr,(tr[0],),FAST)
        bad=copy.deepcopy(r);bad['records'][0]['validation']['charged_probes']+=1
        with self.assertRaises(ValueError):Q.verify(data,bad)
        bad=copy.deepcopy(r);bad['selected']['policy']['default']='macro'
        if bad['selected']['policy']!=r['selected']['policy']:
            with self.assertRaises(ValueError):Q.verify(data,bad)
    def test_normal_synthesis_uses_policy(self):
        g=g0();t=task('named_chain','synthesis');p=Q.make_policy(g,(),default='direct')
        adapt=replace(g,adaptive_policy=Q.canonical(p));r=Y.synthesize(Y.Goal(t.context,'fact',t.targets[0]),{},adapt,max_depth=1)
        self.assertEqual(r.path,(('plan',0),));self.assertTrue(R.same(r.program.run(),t.targets[0]))
    def test_joint_targets_and_priority(self):
        c,ts,g=case('joint_shared');g=replace(g,context_dispatch=True)
        t=Q.Task('joint',c,ts);p=Q.make_policy(g,(),default='macro');r=Q.run(t,g,p,FAST)
        self.assertTrue(R.same(P.verify_bundle(r['bundle']),ts));Q.verify_run(t,g,p,FAST,r,True)
        self.assertEqual(json.loads(r['attempts'][0]['descriptor'])['priority'],'actions')
        old=A.descriptor(c,ts,g,FAST);self.assertNotIn('priority',json.loads(old));self.assertNotIn('adaptive_policy',g.to_data())
    def test_tamper_observation_requires_replay(self):
        g=g0();t=task('named_leaf','tamper');p=Q.make_policy(g,(),default='leaf')
        r=Q.run(t,g,p,FAST);bad=copy.deepcopy(r);bad['attempts'][0]['report']['stats']['trials']+=1;bad['resources']['trials']+=1
        with self.assertRaises(ValueError):Q.verify_run(t,g,p,FAST,bad,True)
    def test_configured_adaptive_grammar(self):
        import tempfile,os
        from pathlib import Path
        from unittest.mock import patch
        g=g0();p=Q.make_policy(g,(),default="leaf");adapt=replace(g,adaptive_policy=Q.canonical(p))
        with tempfile.TemporaryDirectory(dir=".") as directory:
            path=Path(directory)/"grammar.json";path.write_text(json.dumps(adapt.to_data()))
            with patch.dict(os.environ,{"PSOLVE_ADAPTIVE_GRAMMAR":str(path)}):self.assertEqual(Y.configured_grammar().to_data(),adapt.to_data())
    def test_all_unknown_never_refutation(self):
        g=g0();t=task('wrong_middle','negative');p=Q.make_policy(g,(),default='leaf')
        r=Q.run(t,g,p,FAST);self.assertIsNone(r['bundle']);self.assertEqual(r['attempts'][-1]['mode'],'full')
        self.assertIn(r['status'],('unresolved_budget','no_plan_in_grammar'))
if __name__=='__main__':unittest.main()
