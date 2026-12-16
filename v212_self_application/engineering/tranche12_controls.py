"""Exposed structural economic-admission controls, not discovery assessment."""
import unittest
from unittest.mock import patch
from tranche8_controls import DATA,POLICY_DATA,CONFIG,CONFIG5,arena,finish,events,restore
from tranche11_controls import inner,summary
from psolve import curriculum as CU,meta_economics as EC,meta_portfolio as MP
from psolve.program_kernel import Invalid

def new(data=DATA,cfg=CONFIG):
    a,m=arena();return CU.Curriculum(a,m,cfg,CU.plan(a,data))

def advance_until(s,condition):
    for _ in range(12000):
        if condition(s):return s
        if s.done:break
        s.advance()
    raise AssertionError('missing live condition')

class EconomicControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a=finish(new());cls.p=finish(new(POLICY_DATA,CONFIG5))
    def test_actual_observed_declines_and_initial_empty(self):
        for s in (self.a,self.p):
            gates=inner(s,'economy_gate_declined')
            self.assertTrue(gates)
            self.assertTrue(all(e.get('quota',0)==0 for e in gates))
            self.assertFalse(inner(s,'portfolio_task_generated'))
            self.assertFalse(inner(s,'economy_gate_purchased'))
            self.assertTrue(all(e['initial_checked_tasks']==0 for e in events(s,'curriculum_task_start')))
            self.assertGreater(s.m.count['curriculum_branch_economy_ready_peek'],0)
    def test_actual_scoped_history_and_distinct_origin_validation(self):
        s=self.a;a=s.a
        records=[r for r in s.history if r.args[0].args[2].atom=='candidate']
        for r in records:
            EC.validate_records(a,r.args[10],r.args[6],r.args[0].args[1],r.args[4].atom)
            for o in r.args[10].args:
                scope,c,n=EC.observation_parts(a,o,r.args[6])
                self.assertGreater(n,0);self.assertGreater(c,0)
                matched=EC.matching_history(a,s.history,r.args[6],scope)
                self.assertTrue(all(s.history[z.args[0].atom].args[0].args[0].atom=='validate' for z in matched))
        r=next(r for r in records if r.args[0].args[0].atom=='validate' and r.args[10].args)
        o=r.args[10].args[0];scope,_,_=EC.observation_parts(a,o,r.args[6])
        self.assertTrue(EC.matching_history(a,s.history,r.args[6],scope))
        self.assertFalse(EC.matching_history(a,s.history,CU.empty_catalogue(a),scope))
        bad=a.call('economy/observation',*o.args[:3],a.atom(o.args[3].atom+1))
        with self.assertRaises(Invalid):EC.observation_parts(a,bad,r.args[6])
    def test_exact_observation_requery(self):
        # Requery the SAME actually open demand without a search transition.
        # This is not a new mathematical input or a fabricated slice.
        s=new();original=EC.Gate.consider
        def twice(g):
            before=len(g.samples);original(g)
            if len(g.samples)>before and not g.q.en.meta_attempted:original(g)
        with patch.object(EC.Gate,'consider',twice):
            advance_until(s,lambda q:q.m.count['curriculum_branch_economy_observation_reused']>0)
        self.assertTrue(any(e.get('reason')=='unchanged-observed-demand' for e in inner(s,'economy_gate_declined')))
    def test_reservation_arithmetic(self):
        self.assertEqual(EC.allocation(3*4*MP.MIN_TRIAL-1,2,4,10**6),0)
        self.assertEqual(EC.allocation(3*4*MP.MIN_TRIAL,2,4,10**6),MP.MIN_TRIAL)
        self.assertEqual(EC.allocation(10**6,1,4,10**6),0)
        self.assertEqual(EC.allocation(10**6,2,4,3*4*MP.MIN_TRIAL-1),0)
    def test_resume_observations_and_mode(self):
        s=advance_until(new(),lambda q:q.selector is not None and q.selector.economics.samples)
        t=restore(s);off=len(s.events);finish(s);finish(t)
        self.assertEqual(s.events[off:],t.events);self.assertEqual((s.m.paid,s.m.count),(t.m.paid,t.m.count))
        s.a.m=t.a.m=None;self.assertEqual(s.a.pack(s.snapshot()),t.a.pack(t.snapshot()))
        wire=s.a.pack(s.snapshot());a,m=arena();a.m=None
        with self.assertRaises(Invalid):CU.Curriculum.restore(a,m,CONFIG,CU.plan(a,DATA),a.unpack(wire),economic_experiments=False)
    def test_small_quota_setup_rejection(self):
        # Engineering fault injection only: artificially lower local
        # minimum to exercise reservation, not evidence of normal purchase.
        with patch.object(MP,'MIN_TRIAL',4):
            s=advance_until(new(),lambda q:inner(q,'economy_acquisition_abandoned'))
            self.assertTrue(inner(s,'economy_gate_reserved'))
            self.assertFalse(inner(s,'portfolio_task_generated'))
            self.assertTrue(all(e['experiment_paid']>0 for e in inner(s,'economy_acquisition_abandoned')))
            self.assertIsNone(s.selector.economics.reservation)
    def test_forced_tiny_quota_wire_cutoff_resume_and_no_lease(self):
        # Fault injection overrides affordability to exercise actual worker
        # early cutoff, result binding and cost accounting, not performance.
        with patch.object(MP,'MIN_TRIAL',4),patch.object(EC.Gate,'allow',lambda self,required:True):
            s=advance_until(new(),lambda q:inner(q,'portfolio_trial_observed'))
            t=restore(s);off=len(s.events);finish(s);finish(t)
            self.assertEqual(s.events[off:],t.events)
            self.assertEqual((s.m.paid,s.m.count),(t.m.paid,t.m.count))
            self.assertTrue(all(e['outcome']=='trial-incomplete' for e in inner(s,'portfolio_trial_observed')))
            self.assertTrue(inner(s,'economy_payback_observed'))
            self.assertFalse(inner(s,'portfolio_lease_applied'))
            self.assertEqual(summary(s),summary(self.a))
            for r in s.history:
                if r.args[0].args[2].atom=='candidate':
                    EC.validate_records(s.a,r.args[10],r.args[6],r.args[0].args[1],r.args[4].atom)
            # Exact prefix contrast index is populated from actual validation
            # receipts, not from externally supplied proof/cost hypotheses.
            s.a.m=t.a.m=None
            self.assertEqual(s.a.pack(s.snapshot()),t.a.pack(t.snapshot()))
if __name__=='__main__':unittest.main()
