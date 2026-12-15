"""V134 trace credit, shared-frontier fairness, replay and integration."""
import copy,json,unittest
from dataclasses import replace
from psolve import action_learning as W,strategy as Q,agenda as A,definitions as D,reasoning as R,terms as T,synthesis as Y,proofopt as P,curriculum as U
from psolve.evaluate import witness_term
from test_agenda import case,grammar,FAST,transitivity
from strategy_experiment import task
from action_experiment import extra

def g0():return replace(grammar((transitivity(),)),context_dispatch=True,plan_direct=True)
def core(r):
    s=dict(r['stats']);s.pop('action_guidance',None)
    return r['status'],r['score'],r['archive'],r['calls'],r['bundle'],s
class ActionLearningTests(unittest.TestCase):
    def test_traced_baseline_same_search(self):
        for n in ('hidden_middle','recursive_hidden_middle','wrong_middle','joint_shared','quantified_leaf'):
            c,ts,g=case(n);g=replace(g,context_dispatch=True)
            for priority in ('primitive','actions'):
                d=A.descriptor(c,ts,g,FAST,priority=priority);r=A.select(d)
                e=A.descriptor(c,ts,g,FAST,priority=priority,trace=True);s=A.select(e)
                self.assertEqual(W.canonical(core(r)),W.canonical(core(s)),n)
                W.inspect_trace(s);A.verify_report(e,s)
    def test_neutral_is_equivalent_and_fair(self):
        g=g0();t=extra('wide_named','test');base=W.measured(t,g,FAST)
        p=W.profile(g,'coarse',0,0);guided=W.apply(g,p);r=W.measured(t,guided,FAST)
        self.assertEqual(W.canonical(core(base['report'])),W.canonical(core(r['report'])))
        ex=r['report']['action_trace']['expansions'];self.assertEqual([x['queue'] for i,x in enumerate(ex) if (i+1)%W.FAIR==0],['base']*(len(ex)//W.FAIR))
        self.assertEqual(len({e['state'] for e in ex}),len(ex));W.evidence(t,r,guided,FAST,reproduce=True)
    def test_credit_and_censoring(self):
        g=g0();t=extra('wide_named','credit');r=W.measured(t,g,FAST)['report']
        events,popped,credited=W.inspect_trace(r)
        self.assertTrue(credited)
        for i in credited:self.assertIn(events[i][1]['child'],popped)
        censored=[i for i,(x,e) in events.items() if e['status']=='offered' and e['child'] not in popped]
        self.assertFalse(set(censored)&credited)
        obs=W.observations([dict(task=t.to_data(),runs=[dict(report=r)])],'coarse')
        self.assertEqual(sum(x['censored'] for x in obs['actions']),len(censored))
        # A single original source cannot authorize a reward.
        p=W.fit_profile(g,obs,'coarse',1,1);self.assertEqual(p['actions'],[]);self.assertEqual(p['goals'],[])
    def test_learn_repeated_context(self):
        g=g0();ts=tuple(task('named_chain',x) for x in ('learn_A','learn_B'))
        observations=W.observations(W.train(ts,g,FAST),'coarse')
        p=W.fit_profile(g,observations,'coarse',1,1)
        self.assertTrue(p['actions']);self.assertTrue(p['goals'])
        t=task('named_chain','fresh');h=W.apply(g,p);r=W.measured(t,h,FAST)
        self.assertIsNotNone(r['report']['bundle'])
        self.assertGreater(r['report']['stats']['action_guidance']['rewarded_offers'],0)
        W.evidence(t,r,h,FAST,reproduce=True)
    def test_availability_budget_and_negative(self):
        g=g0();t=replace(task('named_chain','unavailable'),available=(0,),positive=False)
        p=W.profile(g,'context',1,1);h=W.apply(g,p)
        r=W.measured(t,h,FAST);self.assertIsNone(r['report']['bundle']);W.evidence(t,r,h,FAST,reproduce=True)
        t=task('named_chain','tight');lim=replace(FAST,trials=1)
        r=W.measured(t,h,lim);self.assertEqual(r['report']['status'],'unresolved_budget');W.evidence(t,r,h,lim,reproduce=True)
    def test_counter_and_lineage_tamper(self):
        g=g0();t=task('named_chain','tamper');r=W.measured(t,g,FAST)
        bad=copy.deepcopy(r);bad['report']['action_trace']['expansions'][0]['trials']+=1
        with self.assertRaises(ValueError):W.evidence(t,bad,g,FAST)
        bad=copy.deepcopy(r);bad['report']['action_trace']['states'][1]['parent']=1
        with self.assertRaises(ValueError):W.evidence(t,bad,g,FAST)
        bad=copy.deepcopy(r);bad['report']['action_trace']['expansions'][0]['goal']['features']['coarse']='forged'
        with self.assertRaises(ValueError):W.evidence(t,bad,g,FAST,reproduce=True)
    def test_profile_validation_and_grammar_compatibility(self):
        g=g0();p=W.profile(g,'coarse',1,1);h=W.apply(g,p)
        self.assertEqual(Y.Grammar.from_data(h.to_data()).to_data(),h.to_data())
        self.assertFalse(h.without('agenda').action_guidance);self.assertFalse(U.forward_grammar(h).action_guidance)
        with self.assertRaises(ValueError):replace(h,definitions=())
        with self.assertRaises(ValueError):W.apply(g,dict(p,weight=100))
        with self.assertRaises(ValueError):W.apply(g,dict(p,actions=[['x',9]]))
    def test_normal_synthesis_and_composition(self):
        g=g0();p=W.profile(g,'coarse',1,0);h=W.apply(g,p);t=task('named_chain','synth')
        r=Y.synthesize(Y.Goal(t.context,'fact',t.targets[0]),{},h,max_depth=1)
        self.assertEqual(r.path,(('plan',0),));self.assertTrue(R.same(r.program.run(),t.targets[0]))
        prev=Q.make_policy(g,(),default='direct');composed=replace(h,adaptive_policy=Q.canonical(prev))
        z=Q.run(t,composed,prev,FAST);self.assertIsNotNone(z['bundle'])
        self.assertEqual(len(z['attempts']),2)
        self.assertNotIn('action_guidance',json.loads(z['attempts'][0]['descriptor'])['grammar'])
        self.assertIn('action_guidance',json.loads(z['attempts'][1]['descriptor'])['grammar'])
        Q.verify_run(t,composed,prev,FAST,z,True)
    def test_policy_minimum_and_tamper(self):
        g=g0();tr=tuple(task('named_chain',p) for p in ('fit1','fit2'));val=(task('named_chain','val'),)
        d=W.descriptor(g,tr,val,FAST);r=W.select(d);self.assertTrue(W.verify(d,r,True))
        q=R.decode(r['query']);self.assertTrue(R.same(T.fast(q)({}),T.evaluate(q,{})))
        self.assertTrue(R.same(witness_term(R.decode(r['witness_query']),{})['witness'],R.decode(r['witness'])))
        bad=copy.deepcopy(r);bad['observations']['coarse']['actions'][0]['credited']+=1
        with self.assertRaises(ValueError):W.verify(d,bad)
        with self.assertRaises(ValueError):W.descriptor(g,tr,(tr[0],),FAST)
    def test_configured_guide(self):
        import os,tempfile
        from pathlib import Path
        from unittest.mock import patch
        g=g0();h=W.apply(g,W.profile(g,"coarse",1,0))
        with tempfile.TemporaryDirectory(dir=".") as directory:
            path=Path(directory)/"guided.json";path.write_text(json.dumps(h.to_data()))
            with patch.dict(os.environ,{"PSOLVE_GUIDED_GRAMMAR":str(path)}):self.assertEqual(Y.configured_grammar().to_data(),h.to_data())
    def test_joint_and_unseen_profile(self):
        c,ts,g=case('joint_shared');g=replace(g,context_dispatch=True)
        p=W.profile(g,'context',1,1,[('unseen',8)],[('unseen',8)])
        t=Q.Task('joint',c,ts);r=W.measured(t,W.apply(g,p),FAST)
        self.assertTrue(R.same(P.verify_bundle(r['report']['bundle']),ts))
        self.assertEqual(r['report']['stats']['action_guidance']['rewarded_offers'],0)
        W.evidence(t,r,W.apply(g,p),FAST,reproduce=True)
if __name__=='__main__':unittest.main()
