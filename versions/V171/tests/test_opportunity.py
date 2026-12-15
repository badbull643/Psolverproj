"""V138 exact rolling opportunity and partial archive controls."""
import copy,unittest
from psolve import opportunity as U,fork as F,decision as E,reasoning as R,terms as T,proofopt as P
from opportunity_experiment import load,settings,task
from opportunity_controls import run_control

class OpportunityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        f,cls.g,cls.p,_=load();_,cls.l,cls.q=settings(f);cls.prior=cls.p['prior']
        cls.t=task('delayed_guard','Ounit');cls.d=E.probe_descriptor(cls.t,cls.g,cls.prior,cls.l)
        cls.diag=U.run(cls.d,cls.q)
    def test_scan_uses_real_later_pops_and_multiple_alternatives(self):
        r=self.diag;self.assertTrue(U.verify(r,True))
        self.assertGreater(len(r['sites']),1);self.assertTrue(any(len(s['candidates'])>1 for s in r['sites']))
        self.assertEqual([s['pop'] for s in r['sites']],sorted(set(s['pop'] for s in r['sites'])))
        self.assertEqual(r['original_report'],F.run(self.d,self.q,'skip')['report'])
    def test_fixed_matches_v137_at_first_pop(self):
        r=F.run(self.d,self.q,'trial');s=self.diag['sites'][0];p=s['pilots'][0]
        self.assertEqual(p['branch'],r['branches'][0])
    def test_horizon_single_continuation(self):
        ps=[p for s in self.diag['sites'] for p in s['pilots'] if p['adaptive']]
        self.assertTrue(any(p['horizon']=='stalled_proxy' for p in ps))
        for p in ps:
            if p['horizon']=='stalled_proxy':
                self.assertFalse(p['observations'][-1]['progress'])
                self.assertLess(p['branch']['continuation']['expanded'],self.q.expansions)
    def test_defer_until_later_route(self):
        seen=set();route=None
        for s in self.diag['sites']:
            for p in s['pilots']:
                k=s['candidates'][p['candidate']]['key'];e=U.effect(self.diag,p)
                if seen and k not in seen and not p['adaptive'] and e['comparable'] and e['gain']>0:
                    route=[dict(key=k,min_gain=e['gain'],max_cost=e['cost'])];break
            if route:break
            seen.update(c['key'] for c in s['candidates'])
        self.assertIsNotNone(route)
        v=U.run(self.d,self.q,'learned_fixed',route);self.assertGreater(U.view(v)['later'],0)
        self.assertEqual(v['sites'][0]['reason'],'deferred');self.assertTrue(v['adopted']);self.assertTrue(U.verify(v,True))
        self.assertLess(v['charged_probes'],E.charge(self.diag['original_counts']))
    def test_two_purchases_paid_and_caps(self):
        v=U.run(self.d,self.q,'screen_adaptive')
        self.assertEqual(U.view(v)['experiments'],2);self.assertGreater(U.view(v)['fallbacks'],0)
        self.assertTrue(U.verify(v,True))
        for k,l in U.CAPS:self.assertLessEqual(v['charged'][k],getattr(self.l,l))
    def test_unknown_abstention(self):
        a=U.run(self.d,self.q,'skip')['legacy'];b=U.run(self.d,self.q,'learned_fixed',[])
        self.assertEqual(a['report'],b['report']);self.assertEqual(a['charged'],b['charged']);self.assertTrue(U.verify(b,True))
    def test_reuse_actual_partial_positive(self):
        r=run_control(self.g,self.prior,self.l,True);a,b,c=(U.view(r['runs'][m]) for m in ('skip','learned_adaptive','learned_reuse'))
        self.assertGreater(c['imported'],0);self.assertLess(c['charged_probes'],b['charged_probes'])
        self.assertGreater(c['charged_probes'],a['charged_probes'])
        self.assertEqual(a['report']['bundle']['costs'],c['report']['bundle']['costs'])
        self.assertTrue(U.verify(r['runs']['learned_reuse'],True))
    def test_reuse_actual_partial_negative_and_tamper(self):
        r=run_control(self.g,self.prior,self.l,False);v=r['runs']['learned_reuse'];self.assertIsNone(v['report']['bundle'])
        self.assertGreater(U.view(v)['imported'],0);self.assertTrue(U.verify(v,True))
        bad=copy.deepcopy(v);bad['sites'][0]['pilots'][0]['merge']['steps'][0]['source']=9999
        with self.assertRaises(ValueError):U.verify(bad)
        bad=copy.deepcopy(v);bad['charged_probes']-=1
        with self.assertRaises(ValueError):U.verify(bad)
    def test_gate_support_and_policy(self):
        self.assertEqual(U.admit(U.fit((self.t,),(self.diag,),False)),[])
        t2=task('delayed_guard','Ounit2');d2=E.probe_descriptor(t2,self.g,self.prior,self.l)
        routes=U.admit(U.fit((self.t,t2),(self.diag,U.run(d2,self.q)),False));self.assertGreater(len(routes),0)
        p=U.policy(self.g,self.prior,self.q,'learned_fixed',routes,self.p['routes'])
        r=U.run_policy(self.t,self.g,p,self.l);self.assertTrue(U.verify(r,True))
        with self.assertRaises(ValueError):U.validate_policy(self.g,dict(p,grammar_key='bad'))
        with self.assertRaises(ValueError):U.validate_routes([dict(key='x',min_gain=0,max_cost=1)])
    def test_ordinary_symbolic_acquisition_minimum(self):
        r=U.minimum([(0,(2,1)),(1,(1,1))]);self.assertEqual(r['index'],1)
        z=R.decode(r['query']);self.assertTrue(R.same(T.evaluate(z,{}),R.decode(r['score'])))
    def test_diagnostic_charge_includes_every_pilot(self):
        r=self.diag;ps=[p for s in r['sites'] for p in s['pilots']]
        self.assertEqual(r['charged_probes'],E.charge(r['original_counts'])+sum(p['branch']['continuation_probes'] for p in ps))
if __name__=='__main__':unittest.main()
