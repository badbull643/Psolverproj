"""Exposed engineering controls; not primary mathematical discovery."""
import collections
import unittest
from tranche5_controls import fixture,until,has,CONFIG5,arena,T,C,D,O,Invalid
from psolve import meta_policy as M
from psolve.residual_unified import Stop


def alternate(endpoint=3,extra=1,syntax=1):
    a,m=arena();x=T.var('x');z=T.wrap(0);one=T.wrap(1)
    goals=[(z+z+z)==0,(one+one+one)==3,T.exists(x,T.integers(0,endpoint),False)]
    if extra:goals.insert(extra,T.And(True,True))
    e=D.Discovery(a,m,C.task(a,a.term(T.And(*goals))),dict(CONFIG5,syntax_cost=syntax))
    e.initialize();return e


def events(e,status):return [row for row in e.events if row['status']==status]

def comparison(e):return until(e,lambda e:has(e,'policy_retained') or has(e,'policy_activated'))

def exact_resume(e,nsteps):
    a,m=e.a,e.m;a.m=None
    wire=e.snapshot();task=a.pack(e.task);a.m=m
    b,n=arena();b.m=None;other=D.Discovery.restore(b,n,b.unpack(task),e.config,wire)
    n.paid=m.paid;n.count=collections.Counter(m.count);b.m=n
    offset=len(e.events)
    for _ in range(nsteps):
        if e.status!='searching':break
        e.expand();other.expand()
    a.m=None;b.m=None
    assert other.snapshot()==e.snapshot()
    assert n.paid==m.paid and n.count==m.count
    assert other.events==e.events[offset:]


class PolicyControls(unittest.TestCase):
    def test_cold_start_no_policy_task_or_math_library(self):
        e=fixture()
        self.assertFalse(e.meta_attempted);self.assertFalse(e.learn.entries);self.assertFalse(e.growth.defs)
        self.assertEqual(e.agenda.bias_credit,0)
        self.assertFalse(any(t.op=='task/policy' for t in e.tasks.active))

    def test_internal_request_retains_real_incumbent(self):
        e=comparison(alternate(3,1));a=e.a
        p=e.meta_selection;t=p.args[0]
        root,snap,base,candidate,origin,horizon,quota=M.parts(a,t)
        self.assertIs(root,e.root_task);self.assertIs(e.agenda.policy,base)
        self.assertIs(e.tasks.memo[t].args[2],p)
        self.assertEqual(e.tasks.memo[t].args[1].op,'result/observed-policy')
        self.assertTrue(has(e,'task_dependency'));self.assertEqual(len(events(e,'meta_task_generated')),1)
        r0,r1=p.args[1:3]
        self.assertEqual(r0.args[3].atom,r1.args[3].atom)
        self.assertNotEqual(r0.args[9].args,r1.args[9].args)
        self.assertEqual(p.args[4].atom,'no-checked-dominance')
        self.assertGreater(r1.args[5].atom,r0.args[5].atom)
        self.assertFalse(has(e,'policy_activated'))
        self.assertGreater(sum(v for k,v in e.m.count.items() if k.startswith('meta_trial_')),0)
        # The observed policy result is not a math claim.
        with self.assertRaises(Invalid):e.tasks.value_proof(t)

    def test_live_policy_application_rollback(self):
        e=comparison(alternate(3,0));p=e.meta_selection
        self.assertEqual(p.args[4].atom,'observed-prefix-dominance')
        t,r0,r1,chosen,why=p.args
        self.assertLess(r1.args[5].atom,r0.args[5].atom)
        self.assertEqual({r.args[0] for r in r0.args[7].args},{r.args[0] for r in r1.args[7].args})
        self.assertIs(e.agenda.policy,chosen);self.assertEqual(e.meta_lease,M.HORIZON)
        start=e.expansions
        until(e,lambda e:has(e,'policy_rollback'))
        self.assertEqual(e.expansions-start,M.HORIZON)
        self.assertEqual(events(e,'policy_applied_to_live_work')[0]['worklet'],r1.args[9].args[0].atom)
        self.assertIs(e.agenda.policy,M.parts(e.a,t)[2]);self.assertEqual(e.meta_lease,0)
        self.assertEqual(len(events(e,'meta_task_generated')),1)

    def test_exact_resume_between_live_trials(self):
        e=until(alternate(),lambda e:len(events(e,'policy_trial_observed'))==1)
        self.assertIsNotNone(e.meta_job);self.assertIsNone(e.meta_selection)
        exact_resume(e,35)

    def test_exact_resume_mid_policy_lease(self):
        e=comparison(alternate(3,0))
        for _ in range(6):e.expand()
        self.assertEqual(e.meta_lease,M.HORIZON-6)
        exact_resume(e,28)

    def test_foreign_frozen_population_and_report_rejected(self):
        e=comparison(alternate());a=e.a;t,r0,r1,chosen,why=e.meta_selection.args
        root,snap,base,candidate,origin,horizon,quota=M.parts(a,t)
        fields=list(origin.args);fields[2]=a.seq(*reversed(fields[2].args))
        bad=a.call('evidence/policy-opportunity',*fields)
        with self.assertRaises(Invalid):M.request(a,root,snap,base,candidate,bad,quota)
        fields=list(r1.args);fields[0]=root
        with self.assertRaises(Invalid):M.choose(a,t,r0,a.call('evidence/policy-trial',*fields))

    def test_shared_outer_meter_and_local_trial_cap(self):
        a,m=arena();tm=M.TrialMeter(m,5);tm.pay('probe',4)
        self.assertEqual(m.count['meta_trial_probe'],4)
        with self.assertRaises(M.TrialStop):tm.pay('probe',2)
        self.assertEqual(m.paid,4)
        m.cap=4
        with self.assertRaises(Stop) as e:tm.pay('probe',1)
        self.assertNotIsInstance(e.exception,M.TrialStop)
        self.assertEqual(tm.paid,4)


if __name__=='__main__':unittest.main()
