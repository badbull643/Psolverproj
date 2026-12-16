"""Demand-driven acquired catalogue engineering, NOT new discovery problems."""
import unittest
from tranche8_controls import DATA,POLICY_DATA,CONFIG,CONFIG5,arena,finish,events,restore
from psolve import curriculum as CU,selective_activation as SA,learned_dispatch as V
from psolve.program_kernel import Invalid

def new(data=DATA,cfg=CONFIG,selective=True):
    a,m=arena();return CU.Curriculum(a,m,cfg,CU.plan(a,data),selective=selective,portfolio_experiments=False)

def summaries(s):
    return [(r.args[0].args[0].atom,r.args[0].args[2].atom,r.args[1].atom) for r in s.history]

class SelectiveControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fast=finish(new());cls.whole=finish(new(selective=False))
        cls.policy=finish(new(POLICY_DATA,CONFIG5));cls.wholepolicy=finish(new(POLICY_DATA,CONFIG5,False))

    def test_matched_coverage_and_unchanged_catalogue(self):
        for a,b in ((self.fast,self.whole),(self.policy,self.wholepolicy)):
            self.assertEqual(summaries(a),summaries(b))
            self.assertEqual(a.a.pack(a.catalogue),b.a.pack(b.catalogue))
            self.assertTrue(all(x['initial_checked_tasks']==x['initial_fragment_names']==0 for x in events(a,'curriculum_task_start')))
            self.assertTrue(events(a,'curriculum_portfolio_dormant'))
            self.assertFalse(events(b,'curriculum_portfolio_dormant'))
            self.assertTrue(all(x['inherited_programs']==x['inherited_grammar']==0 for x in events(a,'curriculum_task_start') if x['mode']=='candidate'))

    def test_actual_demand_uses_and_no_permanent_deletion(self):
        s=self.fast;a=s.a;cat=s.catalogue
        programs={e.args[0].args[0].atom:e for e in cat.args[0].args[0].args}
        names={e.args[0].atom for e in cat.args[1].args[0].args}
        act=events(s,'curriculum_name_activated')
        self.assertTrue(act)
        for e in act:
            task=a.unpack(e['demand'])
            self.assertEqual(task.op,'task/prove')
            if e['kind']=='program':
                self.assertIn(e['name'],programs)
                self.assertTrue(V.compatible(a,programs[e['name']].args[0].args[1],task.args[0]))
            elif e['kind']=='grammar':
                self.assertIn(e['name'],names);self.assertEqual(task.args[0].op,'term/exists')
        positive=[e for e in events(s,'curriculum_task_finished') if e['mode']=='candidate' and e['outcome']=='certified']
        self.assertTrue(all(e['telemetry']['program_hits']>0 and e['telemetry']['dormant_programs']>0 for e in positive))
        self.assertTrue(any(e['telemetry'].get('program_rejections',0)>0 for e in events(s,'curriculum_task_finished') if e['mode']=='candidate'))
        self.assertGreater(s.m.count['curriculum_branch_portfolio_transport_hit'],0)
        self.assertEqual(len(programs),9);self.assertEqual(len(names),1)

    def test_policy_demand_and_real_rollback(self):
        s=self.policy
        vals=[e for e in events(s,'curriculum_task_finished') if e['role']=='validate' and e['mode']=='candidate']
        self.assertEqual(vals[0]['telemetry']['name_observations'],[])
        self.assertTrue(any(r['kind']=='policy' for r in events(s,'curriculum_name_activated')))
        # The practice, which uses the whole training catalogue, retains
        # its original lease as well.
        self.assertEqual(len(events(s,'curriculum_policy_used')),len(events(s,'curriculum_policy_rollback')))
        self.assertEqual(len(events(s,'curriculum_policy_used')),2)

    def test_validation_rank_frozen_before_transfer(self):
        s=new()
        while not (s.selector and s.schedule[s.index].args[0].atom=='transfer'):s.advance()
        q=s.selector;self.assertTrue(q.scores)
        for rows in q.byhead.values():
            keys=[q.rank('program',e.args[0].args[0].atom) for e in rows]
            self.assertEqual(keys,sorted(keys))
        prior=dict(q.scores)
        for _ in range(5):
            if s.selector is not q:break
            s.advance()
        self.assertEqual(q.scores,prior)

    def test_exact_resume_after_actual_activation(self):
        s=new()
        while not (s.selector and s.selector.observed):s.advance()
        t=restore(s,DATA);off=len(s.events)
        finish(s);finish(t)
        self.assertEqual(s.events[off:],t.events)
        self.assertEqual((s.m.paid,s.m.count),(t.m.paid,t.m.count))
        s.a.m=t.a.m=None
        self.assertEqual(s.a.pack(s.snapshot()),t.a.pack(t.snapshot()))

    def test_exact_resume_during_selectively_leased_policy(self):
        s=new(POLICY_DATA,CONFIG5)
        while not (s.selector and s.lease):
            self.assertFalse(s.done);s.advance()
        self.assertTrue(s.selector.policy_done)
        t=restore(s,POLICY_DATA);off=len(s.events);finish(s);finish(t)
        self.assertEqual(s.events[off:],t.events)
        self.assertEqual((s.m.paid,s.m.count),(t.m.paid,t.m.count))
        s.a.m=t.a.m=None;self.assertEqual(s.a.pack(s.snapshot()),t.a.pack(t.snapshot()))

    def test_foreign_transport_or_mode_rejected(self):
        s=new()
        while not (s.selector and s.selector.observed):s.advance()
        a=s.a;old=a.m;a.m=None
        try:
            fields=list(s.snapshot().args);arena_cache,book,sel=fields[8].args
            rec,rows,done,transport=sel.args
            changed=a.call('session/selective-activation',rec,rows,done,a.seq(*transport.args,a.atom('foreign-origin')))
            fields[8]=a.call('session/selective-cache',arena_cache,book,changed)
            wire=a.pack(a.call('session/state',*fields));valid=a.pack(s.snapshot())
        finally:a.m=old
        for w,mode in ((wire,True),(valid,False)):
            b,n=arena();b.m=None;p=CU.plan(b,DATA)
            with self.assertRaises(Invalid):CU.Curriculum.restore(b,n,CONFIG,p,b.unpack(w),selective=mode,portfolio_experiments=False)

if __name__=='__main__':unittest.main()
