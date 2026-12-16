"""Exposed session engineering: no new mathematical discovery benchmark."""
import collections
import unittest
from tranche2_controls import arena,CONFIG,M,U,Invalid
from tranche5_controls import CONFIG5
from psolve import curriculum as CU,scoped_proof as C
from psolve.structural_runtime import RuntimeArena

def row(role,term,parameters=None):
    return dict(role=role,mission=dict(schema=M.SCHEMA,kind='evaluate',parameters=parameters or {},term=term))

DATA=dict(schema=CU.SCHEMA,branch_paid_cap=200000,branch_steps=700,tasks=[
    row('train','True and False'),
    row('train','member((0+1)+1,integers(0,10))'),
    row('train','member((1+1)+1,integers(0,10))'),
    row('validate','exists(x,integers(0,10),x==2+1+1)'),
    row('validate','member((2+1)+1,integers(5,10))'),
    row('transfer','exists(x,integers(0,10),x==3+1+1)'),
    row('transfer','exists(x,integers(0,2),False)')])

POLICY_DATA=dict(schema=CU.SCHEMA,branch_paid_cap=800000,branch_steps=700,tasks=[
    row('train','(0+0+0==0) and (1+1+1==3) and exists(x,integers(0,3),False)'),
    row('validate','True and True'),row('transfer','(2+2)==4')])

def session(data=DATA,config=CONFIG):
    a,m=arena();return CU.Curriculum(a,m,config,CU.plan(a,data),selective=False)

def finish(s):
    for _ in range(12000):
        if s.done:return s
        s.advance()
    raise AssertionError('session did not terminate')

def events(s,k):return [e for e in s.events if e['status']==k]

def restore(s,data=DATA):
    a=s.a;old=a.m;a.m=None
    try:wire=a.pack(s.snapshot())
    finally:a.m=old
    b,n=arena();b.m=None
    q=CU.plan(b,data);t=CU.Curriculum.restore(b,n,s.config,q,b.unpack(wire),selective=s.selective,portfolio_experiments=s.portfolio_experiments,economic_experiments=s.economic_experiments)
    n.paid=s.m.paid;n.count=collections.Counter(s.m.count);t.attach_meter()
    return t

class CurriculumControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.s=finish(session())

    def test_empty_origin_and_actual_practice(self):
        s=self.s;a=s.a
        init=events(s,'curriculum_task_start')[0]
        self.assertEqual((init['inherited_programs'],init['inherited_grammar'],init['initial_checked_tasks']),(0,0,0))
        self.assertTrue(all(e['initial_checked_tasks']==e['initial_fragment_names']==0 for e in events(s,'curriculum_task_start')))
        gen=events(s,'curriculum_practice_generated');self.assertEqual(len(gen),1)
        practices=[r for r in s.history if r.args[0].args[0].atom=='practice']
        self.assertEqual(len(practices),1);self.assertEqual(practices[0].args[1].atom,'bounded')
        orig=s.history[0].args[9];root,edge,task,outcome,path=CU.practice_parts(a,s.m,orig)
        self.assertIs(task,practices[0].args[0].args[1])
        self.assertNotIn(task,[r.args[1] for r in s.plan.args[0].args])

    def test_live_acquisition_reuse_rejection_and_frozen_selection(self):
        s=self.s;a=s.a;cat=s.catalogue
        self.assertEqual(len(cat.args[0].args[0].args),9)
        self.assertEqual(len(cat.args[1].args[0].args),1)
        self.assertGreater(len(cat.args[2].args),0)
        self.assertTrue(all(r.args[2].atom<4 for r in cat.args[2].args))
        rows=events(s,'curriculum_task_finished')
        validate=[r for r in rows if r['role']=='validate'];transfer=[r for r in rows if r['role']=='transfer']
        for part in (validate,transfer):
            self.assertEqual([r['outcome'] for r in part],['certified','certified','bounded','bounded'])
            self.assertGreater(part[1]['telemetry']['program_hits'],0)
            self.assertGreater(part[3]['telemetry']['program_rejections'],0)
            self.assertGreater(part[1]['telemetry']['setup_paid'],part[0]['telemetry']['setup_paid'])
        self.assertGreater(transfer[3]['telemetry']['grammar_generated'],0)
        self.assertGreater(transfer[3]['telemetry']['grammar_used'],0)
        self.assertEqual(s.selection.args[1].atom,'cold')
        v=a.value(s.selection.args[2]);self.assertEqual(v[:2],(1,1));self.assertGreater(v[3],v[2])
        self.assertTrue(all(r.args[7] is cat for r in s.history[4:]))
        self.assertIs(CU.select(a,s.history),s.selection)

    def test_schema_and_exact_overlap_denied(self):
        a,m=arena()
        for data in (dict(DATA,catalogue=[]),dict(DATA,tasks=[dict(DATA['tasks'][0],answer=True),*DATA['tasks'][1:]]),
                     dict(DATA,tasks=[row('train','x==3',{'x':3}),row('validate','3==3'),row('transfer','True')]),
                     dict(DATA,tasks=[row('validate','True'),row('train','False'),row('transfer','1==1')])):
            with self.assertRaises((Invalid,ValueError)):CU.plan(a,data)

    def test_corrupt_origin_or_report_rejected(self):
        s=self.s;a=s.a;old=a.m;a.m=None
        try:
            snap=s.snapshot();fields=list(snap.args);reports=list(fields[3].args);r=list(reports[0].args)
            r[9]=a.call('session/practice-origin',*r[9].args[:-1],a.seq());reports[0]=a.call('session/report',*r)
            fields[3]=a.seq(*reports);wire=a.pack(a.call('session/state',*fields))
        finally:a.m=old
        b,n=arena();b.m=None;p=CU.plan(b,DATA)
        with self.assertRaises(Invalid):CU.Curriculum.restore(b,n,s.config,p,b.unpack(wire),selective=False)

    def test_active_and_between_branch_exact_resume(self):
        s=session()
        while not (s.index==4 and s.active is None):s.advance()
        t=restore(s);off=len(s.events)
        while not (s.index==5 and s.active is not None and s.active.expansions>=10):
            s.advance();t.advance()
        self.assertEqual(s.events[off:],t.events)
        u=restore(s);off=len(s.events);finish(s);finish(u)
        self.assertEqual(s.events[off:],u.events)
        self.assertEqual((s.m.paid,s.m.count),(u.m.paid,u.m.count))
        s.a.m=u.a.m=None
        self.assertEqual(s.a.pack(s.snapshot()),u.a.pack(u.snapshot()))

    def test_real_policy_origin_used_and_rolled_back_on_new_root(self):
        s=session(POLICY_DATA,CONFIG5)
        while not s.lease:
            self.assertFalse(s.done);s.advance()
        self.assertEqual(s.catalogue.args[3].op,'session/policy-origin')
        provenance=s.catalogue.args[3];s.advance()
        self.assertTrue(events(s,'curriculum_policy_used'))
        if s.lease:
            t=restore(s,POLICY_DATA);off=len(s.events)
            finish(s);finish(t)
            self.assertEqual(s.events[off:],t.events)
            self.assertEqual((s.m.paid,s.m.count),(t.m.paid,t.m.count))
        else:finish(s)
        self.assertIs(s.catalogue.args[3],provenance)
        leases=events(s,'curriculum_policy_lease');used=events(s,'curriculum_policy_used')
        rollback=events(s,'curriculum_policy_rollback')
        self.assertEqual(len(leases),len(used));self.assertEqual(len(leases),len(rollback))
        self.assertTrue(any(e['branch']>1 for e in used))
        self.assertEqual(s.selection.args[1].atom,'cold')

    def test_meter_local_cutoff_and_global_cutoff(self):
        limited=finish(session(dict(DATA,branch_paid_cap=5)))
        self.assertTrue(all(r.args[1].atom=='bounded' for r in limited.history))
        self.assertFalse(limited.catalogue.args[0].args[0].args)
        a,m=arena();branch=CU.BranchMeter(m,10);branch.pay('test',10)
        with self.assertRaises(CU.LocalStop):branch.pay('test')
        m.cap=m.paid
        with self.assertRaises(CU.OuterStop):CU.BranchMeter(m,10).pay('test')

if __name__=='__main__':unittest.main()
