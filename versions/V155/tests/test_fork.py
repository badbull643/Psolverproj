"""V137 live continuation, isolation, resource accounting and purchase."""
import copy,json,unittest
from pathlib import Path
from dataclasses import replace
from psolve import fork as F,decision as E,agenda as A,action_learning as W,joint_learning as J,strategy as Q,proofopt as P,reasoning as R,terms as T
from decision_experiment import make
from strategy_experiment import base
from test_agenda import FAST

class ForkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g,_=base(json.loads(Path('tests/fixtures/v133_adaptive_strategy.json').read_text()))
        cls.prior=json.loads(Path('runs/v135_development/selected_profile.json').read_text())
        cls.t=make('named_chain','Funit');cls.d=E.probe_descriptor(cls.t,cls.g,cls.prior,FAST);cls.q=E.Quota()
    def test_live_equivalent_to_replay(self):
        old=E.pair(self.d,self.q);r=F.run(self.d,self.q)
        self.assertTrue(F.compare_historical(old,r));self.assertTrue(F.verify(r,True))
        self.assertGreater(r['prefix_replay_avoided'],0)
        self.assertEqual(r['charged_probes']+r['prefix_replay_avoided'],old['effect']['total_experiment_probes'])
        self.assertEqual(len(r['copy_work']),2)
    def test_later_and_shared_fork_equivalence(self):
        t=make('three_shared','Fshared');d=E.probe_descriptor(t,self.g,self.prior,FAST)
        for k in (2,4,8):
            r=F.run(d,self.q,'diagnostic',min_pop=k)
            self.assertTrue(F.compare_historical(E.pair(d,self.q,k),r))
    def test_adoption_checked_and_not_reexecuted(self):
        r=F.run(self.d,self.q,'always');self.assertTrue(r['adopted']);self.assertEqual(r['reason'],'adopted')
        self.assertEqual(r['report'],r['branches'][r['decision']['index']]['report'])
        self.assertTrue(R.same(P.verify_bundle(r['report']['bundle']),self.t.targets));self.assertTrue(F.verify(r,True))
        self.assertEqual(r['charged_probes'],r['branches'][0]['prefix_probes']+sum(b['continuation_probes'] for b in r['branches']))
    def test_paid_fallback_and_reserved_caps(self):
        q=E.Quota(trials=1,guard_trials=1,states=1,nodes=1,expansions=1)
        r=F.run(self.d,q,'always');self.assertEqual(r['reason'],'charged_fallback');self.assertFalse(r['adopted'])
        self.assertIsNotNone(r['report']['bundle']);self.assertTrue(F.verify(r,True))
        self.assertEqual(r['charged_probes'],E.charge(r['original_counts'])+sum(b['continuation_probes'] for b in r['branches']))
        self.assertLessEqual(r['charged']['trials'],FAST.trials)
    def test_single_trial_adoption_and_fallback(self):
        r=F.run(self.d,self.q,'trial');self.assertEqual(len(r['branches']),1);self.assertTrue(r['adopted']);self.assertTrue(F.verify(r,True))
        q=E.Quota(trials=1,guard_trials=1,states=1,nodes=1,expansions=1);s=F.run(self.d,q,'trial')
        self.assertEqual(s['reason'],'charged_fallback');self.assertIsNotNone(s['report']['bundle']);self.assertTrue(F.verify(s,True))
    def test_unknown_and_skip(self):
        a=F.run(self.d,self.q,'skip');b=F.run(self.d,self.q,'gated_trial',['foreign'])
        self.assertEqual(a['report'],b['report']);self.assertEqual(a['charged'],b['charged'])
        self.assertEqual(b['reason'],'abstained')
        self.assertTrue(F.verify(b,True))
    def test_tamper_and_branch_cost(self):
        r=F.run(self.d,self.q,'always');bad=copy.deepcopy(r);bad['charged_probes']-=1
        with self.assertRaises(ValueError):F.verify(bad)
        bad=copy.deepcopy(r);bad['branches'][0]['snapshot_sha256']='foreign'
        with self.assertRaises(ValueError):F.verify(bad)
    def test_negative_and_unavailable_roots(self):
        t=replace(self.t,available=(0,),positive=False)
        d=E.probe_descriptor(t,self.g,self.prior,FAST);r=F.run(d,self.q,'always')
        self.assertIsNone(r['report']['bundle']);self.assertTrue(F.verify(r,True))
        for b in r['branches']:self.assertIsNone(b['report']['bundle'])
    def test_screen_pure_and_copy(self):
        old=E.pair(self.d,self.q);r=F.run(self.d,self.q)
        self.assertTrue(F.compare_historical(old,r));self.assertGreater(r['screen']['feature_checks'],0)
        self.assertTrue(all(w['proof_registers']>0 for w in r['copy_work']))
    def test_gate_and_purchase_policy(self):
        a=F.run(self.d,self.q,'skip');b=F.run(self.d,self.q,'trial')
        table=F.fit((self.t,),(a,),(b,),'context_key');self.assertEqual(F.admit(table),[])
        p=F.purchase_policy(self.g,self.prior,self.q,'gated_trial',['foreign'])
        self.assertEqual(F.run_policy(self.t,self.g,p,FAST)['charged_probes'],a['charged_probes'])
        with self.assertRaises(ValueError):F.validate_policy(self.g,dict(p,mode='invalid'))
        rec=[dict(mode=m,metrics=F.metrics((self.t,),(r,),FAST)) for m,r in [('skip',a),('trial',b)]]
        s=F.select_records(rec);self.assertTrue(R.same(R.decode(s['score']),T.evaluate(R.decode(s['query']),{})))
if __name__=='__main__':unittest.main()
