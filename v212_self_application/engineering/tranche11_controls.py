"""Exposed structural experiments only; no new mathematical problem."""
import unittest
from tranche8_controls import DATA,POLICY_DATA,CONFIG,CONFIG5,arena,finish,events,restore
from psolve import curriculum as CU,meta_portfolio as MP
from psolve.program_kernel import Invalid

def new(data=DATA,cfg=CONFIG,experiments=True):
    a,m=arena();return CU.Curriculum(a,m,cfg,CU.plan(a,data),portfolio_experiments=experiments,economic_experiments=False)

def inner(s,k):return [dict(e['event'],branch=e['branch']) for e in events(s,'curriculum_engine_event') if e['event']['status']==k]
def summary(s):return [(r.args[0].args[0].atom,r.args[0].args[2].atom,r.args[1].atom) for r in s.history]
def advance_to(s,k):
    while not inner(s,k):
        if s.done:raise AssertionError(k)
        s.advance()
    return s

class MarginalControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s=finish(new());cls.old=finish(new(experiments=False))
        cls.p=finish(new(POLICY_DATA,CONFIG5))
    def test_matched_actual_arms_and_paid_costs(self):
        for s in (self.s,self.p):
            a=s.a;tasks=inner(s,'portfolio_task_generated')
            trials=inner(s,'portfolio_trial_observed');decisions=inner(s,'portfolio_task_checked')
            self.assertTrue(tasks)
            self.assertEqual(len(tasks),len(decisions))
            for e in tasks:
                t=a.unpack(e['task']);offers=MP.parts(a,t)[4]
                rows=[x for x in trials if x['branch']==e['branch']]
                self.assertEqual([x['mask'] for x in rows],list(range(1<<len(offers))))
                for i,r in enumerate(rows):
                    MP.trial_parts(a,t,a.unpack(r['report']),i)
                    self.assertGreaterEqual(r['trial_paid'],r['clone_paid']+r['activation_paid']+r['search_paid'])
                self.assertEqual(len(set(r['clone_paid'] for r in rows)),1)
            self.assertGreater(s.m.count['curriculum_branch_meta_trial_agenda_step'],0)
    def test_direct_route_and_rollback(self):
        self.assertEqual(summary(self.s),summary(self.old))
        self.assertEqual(self.s.a.pack(self.s.catalogue),self.old.a.pack(self.old.catalogue))
        self.assertFalse(inner(self.old,'portfolio_task_generated'))
        for s in (self.s,self.p):
            self.assertEqual(len(inner(s,'portfolio_lease_applied')),len(inner(s,'portfolio_lease_rollback')))
            self.assertTrue(all(x['mask']==0 for x in inner(s,'portfolio_task_checked')))
            self.assertTrue(inner(s,'portfolio_live_demand'))
            self.assertTrue(all(x['initial_checked_tasks']==0 for x in events(s,'curriculum_task_start')))
    def test_resume_mid_arm_and_lease(self):
        for k in ('portfolio_trial_observed','portfolio_lease_applied'):
            s=advance_to(new(),k);t=restore(s);off=len(s.events)
            finish(s);finish(t)
            self.assertEqual(s.events[off:],t.events)
            self.assertEqual((s.m.paid,s.m.count),(t.m.paid,t.m.count))
            s.a.m=t.a.m=None;self.assertEqual(s.a.pack(s.snapshot()),t.a.pack(t.snapshot()))
    def test_foreign_arm_and_missing_combinations_rejected(self):
        s=advance_to(new(),'portfolio_task_checked');b=s.b
        p=s.selector.experiment();t,rows,choice,why=p.args
        with self.assertRaises(Invalid):MP.choose(b,t,rows.args[:-1])
        with self.assertRaises(Invalid):MP.trial_parts(b,t,rows.args[1],0)
        r=rows.args[0];fields=list(r.args);fields[7]=b.atom(0)
        bad=b.call('evidence/portfolio-trial',*fields)
        with self.assertRaises(Invalid):MP.trial_parts(b,t,bad,0)
        with self.assertRaises(Invalid):MP.binding(b,t,b.call('evidence/portfolio-selection',t,rows,b.atom(1),why))
    def test_foreign_demand_and_mode_rejected(self):
        s=advance_to(new(),'portfolio_task_generated');b=s.b
        t=s.active.agenda.jobs[s.active.meta_job].state.args[0];fields=list(t.args)
        fields[2]=b.call('worklet/id',b.atom(999999))
        with self.assertRaises(Invalid):MP.parts(b,b.call('task/portfolio',*fields))
        a=s.a;a.m=None;wire=a.pack(s.snapshot())
        z,m=arena();z.m=None
        with self.assertRaises(Invalid):CU.Curriculum.restore(z,m,CONFIG,CU.plan(z,DATA),z.unpack(wire),portfolio_experiments=False)
    def test_caps_and_no_cross_branch_proof_memo(self):
        for s in (self.s,self.p):
            for e in inner(s,'portfolio_trial_observed'):
                self.assertLessEqual(e['steps'],MP.HORIZON)
                self.assertLessEqual(e['clone_paid']+e['activation_paid']+e['search_paid'],MP.MAX_TRIAL)
            for r in s.history:
                self.assertLessEqual(r.args[3].atom,s.plan.args[1].atom)
                if r.args[0].args[0].atom in ('validate','transfer'):
                    self.assertIs(r.args[7],s.catalogue)
                    if r.args[0].args[2].atom=='candidate':self.assertIs(r.args[6],r.args[7])
if __name__=='__main__':unittest.main()
