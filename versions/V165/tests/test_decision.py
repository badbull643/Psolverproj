"""V136 exact-state intervention, resource and profile controls."""
import copy,json,unittest
from pathlib import Path
from dataclasses import replace
from psolve import decision as E,agenda as A,action_learning as W,joint_learning as J,strategy as Q,synthesis as Y,reasoning as R,proofopt as P,terms as T
from strategy_experiment import task,base
from joint_experiment import new
from test_agenda import FAST

class DecisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g,_=base(json.loads(Path('tests/fixtures/v133_adaptive_strategy.json').read_text()))
        cls.prior=json.loads(Path('runs/v135_development/selected_profile.json').read_text())
        cls.t=task('named_chain','Dunit')
        cls.d=E.probe_descriptor(cls.t,cls.g,cls.prior,FAST)
        cls.q=E.Quota(trials=64,guard_trials=64,states=64,nodes=32,expansions=32)
        cls.pair=E.pair(cls.d,cls.q)
    def test_exact_prefix_and_incumbent(self):
        p=self.pair;s=p['capture']['snapshot']
        self.assertIsNotNone(s)
        self.assertNotEqual(s['incumbent'],s['alternative'])
        self.assertEqual(s['expanded'],E.MIN_POP)
        self.assertTrue(E.verify_pair(self.d,self.q,p,True))
        m=p['effect']['minimum'];self.assertEqual(m['score'],T.evaluate(R.decode(m['query']),{}))
        self.assertEqual(m['selected'],'alternative' if p['effect']['win'] else 'incumbent')
        original=A.select(self.d);capt=p['capture']['baseline']
        for k in ('status','score','bundle','archive','calls','stats'):self.assertEqual(W.canonical(original[k]),W.canonical(capt[k]))
        for r in p['branches']:
            self.assertEqual(r['snapshot_sha256'],p['capture']['snapshot_sha256'])
            self.assertEqual(r['prefix_probes'],E.charge(s['counters']))
            self.assertTrue(R.same(P.verify_bundle(r['report']['bundle']),self.t.targets))
    def test_tampered_snapshot_even_with_new_hash(self):
        c=copy.deepcopy(self.pair['capture'])
        c['snapshot']['gains'][0]+=1;c['snapshot_sha256']=E.digest(c['snapshot'])
        with self.assertRaises(ValueError):E.continuation(c,'alternative',self.q)
    def test_branch_isolation(self):
        c=self.pair['capture'];f=W.canonical(c)
        b=E.continuation(c,'alternative',self.q);a=E.continuation(c,'incumbent',self.q)
        self.assertEqual(W.canonical(c),f)
        self.assertEqual(W.canonical([a,b]),W.canonical(self.pair['branches']))
    def test_continuation_horizon_and_charge(self):
        q=E.Quota(trials=1,guard_trials=1,states=1,nodes=1,expansions=1)
        p=E.pair(self.d,q)
        for r in p['branches']:
            self.assertLessEqual(r['continuation']['expanded'],1)
            self.assertLessEqual(r['continuation']['trials'],1)
            self.assertLessEqual(r['continuation']['guard_trials'],1)
            self.assertEqual(r['continuation']['leaf_trials'],0)
        self.assertFalse(p['effect']['comparable'])
        self.assertIsNone(p['effect']['delta'])
    def test_effect_and_counter_tamper(self):
        bad=copy.deepcopy(self.pair);bad['effect']['delta']=999
        with self.assertRaises(ValueError):E.verify_pair(self.d,self.q,bad)
        bad=copy.deepcopy(self.pair);bad['branches'][0]['continuation_probes']+=1
        with self.assertRaises(ValueError):E.verify_pair(self.d,self.q,bad)
    def test_later_checkpoint(self):
        r=E.pair(self.d,self.q,4)
        if r['capture']['snapshot'] is not None:self.assertGreaterEqual(r['capture']['snapshot']['expanded'],4)
        self.assertTrue(E.verify_pair(self.d,self.q,r,True,4))
        with self.assertRaises(ValueError):E.verify_pair(self.d,self.q,r)
    def test_no_checkpoint(self):
        t=task('named_leaf','Dsimple')
        d=E.probe_descriptor(t,self.g,self.prior,FAST);r=E.pair(d,self.q)
        self.assertIsNone(r['capture']['snapshot']);self.assertEqual(r['branches'],[]);self.assertIsNone(r['effect'])
    def test_available_roots(self):
        t=replace(self.t,available=(0,),positive=False)
        d=E.probe_descriptor(t,self.g,self.prior,FAST);r=E.pair(d,self.q)
        self.assertIsNone(r['capture']['baseline']['bundle'])
        for b in r['branches']:self.assertIsNone(b['report']['bundle'])
        self.assertTrue(E.verify_pair(d,self.q,r,True))
    def test_profile_mode_unknown_and_forced_switch(self):
        base=E.measured(self.t,W.apply(self.g,self.prior),FAST)['report']
        p=E.profile(self.g,self.prior,'gated','coarse',['foreign'])
        r=E.measured(self.t,W.apply(self.g,p),FAST)['report']
        self.assertEqual(base['bundle'],r['bundle'])
        self.assertEqual(J.probes(base),J.probes(r))
        self.assertEqual(r['stats']['action_guidance']['decision_control']['switched'],0)
        k=self.pair['capture']['snapshot']['keys']['coarse']
        p=E.profile(self.g,self.prior,'gated','coarse',[k])
        h=W.apply(self.g,p);r=E.measured(self.t,h,FAST)['report']
        self.assertEqual(r['stats']['action_guidance']['decision_control']['switched'],1)
        self.assertTrue(R.same(P.verify_bundle(r['bundle']),self.t.targets))
        self.assertEqual(Y.Grammar.from_data(h.to_data()).to_data(),h.to_data())
        with self.assertRaises(ValueError):W.apply(self.g,dict(p,mode='bogus'))
    def test_gate_veto_and_distinct_support(self):
        rows=[dict(key='a',sources=1,losses=0,uncertain=0,negative_proofs=0),dict(key='b',sources=2,losses=1,uncertain=0,negative_proofs=0),dict(key='c',sources=2,losses=0,uncertain=1,negative_proofs=0),dict(key='d',sources=2,losses=0,uncertain=0,negative_proofs=0)]
        self.assertEqual(E.routes(rows),['d'])
    def test_ordinary_policy_and_composition(self):
        tr=tuple(task('named_chain',p) for p in ('Dtrain1','Dtrain2'));val=(task('named_chain','Dval'),)
        d=E.descriptor(self.g,self.prior,tr,val,FAST,self.q);r=E.select(d)
        self.assertTrue(E.verify(d,r,True))
        q=R.decode(r['query']);self.assertTrue(R.same(T.fast(q)({}),T.evaluate(q,{})))
        bad=copy.deepcopy(r);bad['tables']['coarse'][0]['wins']+=1
        with self.assertRaises(ValueError):E.verify(d,bad)
        h=W.apply(self.g,r['selected']['profile'])
        p=Y.synthesize(Y.Goal(self.t.context,'fact',self.t.targets[0]),{},h,max_depth=1)
        self.assertTrue(R.same(p.program.run(),self.t.targets[0]))
        prev=Q.make_policy(self.g,(),default='direct');h=replace(h,adaptive_policy=Q.canonical(prev))
        z=Q.run(self.t,h,prev,FAST);self.assertTrue(Q.verify_run(self.t,h,prev,FAST,z,True));self.assertIsNotNone(z['bundle'])

if __name__=='__main__':unittest.main()
