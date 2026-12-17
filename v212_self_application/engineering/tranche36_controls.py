"""Exposed construction-learning controls; not blind discovery evidence."""
import collections
import time
import unittest
from psolve import base_objects as O, construction_learning as CL, curriculum as CU, residual_unified as U
from psolve.structural_runtime import RuntimeArena
from psolve.program_kernel import Invalid
from tranche8_controls import row

CONFIG=dict(paid_cap=100_000_000,wall_seconds=300,syntax_cost=1,syntax_terms=200,
            proof_steps=40,frontier_states=1600,checkpoint_every=25,memory_bytes=512*1024*1024,
            library_cap=32,construction_learning=True,structural_handoffs=False,
            construction_search=True,structural_self_optimization=True,structural_reasoning=True,strategy_episode_width=0)
DATA=dict(schema=CU.SCHEMA,branch_paid_cap=5_000_000,branch_steps=10000,tasks=[
    row('train','exists(x, integers(), 3*x==21)'),
    row('train','exists(x, integers(), 5*x==55)'),
    row('validate','exists(x, integers(), 7*x==91)'),
    row('transfer','exists(x, integers(), 11*x==187)'),
    row('transfer','exists(x, integers(), 13*x==19)')])
def arena():
    return RuntimeArena(None),U.Meter(CONFIG['paid_cap'],time.monotonic()+CONFIG['wall_seconds'])
def session():
    a,m=arena();a.m=m
    return CU.Curriculum(a,m,CONFIG,CU.plan(a,DATA),selective=True,portfolio_experiments=False,economic_experiments=False)
def until(s,p):
    for _ in range(30000):
        if p(s):return s
        if s.done:break
        s.advance()
    raise AssertionError((s.index,s.ticks))
def finish(s):return until(s,lambda z:z.done)
def restore(s,mutate=None):
    a=s.a;old=a.m;a.m=None
    try:
        state=s.snapshot()
        wire=a.pack(mutate(a,state) if mutate else state)
    finally:a.m=old
    b,n=arena();q=CU.plan(b,DATA)
    t=CU.Curriculum.restore(b,n,s.config,q,b.unpack(wire),selective=True,portfolio_experiments=False,economic_experiments=False)
    n.paid=s.m.paid;n.count=collections.Counter(s.m.count);t.attach_meter()
    return t
def opened(s):
    return s.index==4 and s.active is not None and any(k in s.active.agenda.jobs for k in s.active.choices.offers)
def ev(s,status):
    return [e for e in s.events if e['status']=='curriculum_engine_event' and e['event']['status']==status]
class ConstructionControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.s=finish(session())
    def test_general_b_constructor_induction(self):
        a,m=arena()
        def pair(n):
            x=a.atom(n);symbol=a.symbol('generic/tag');name=a.atom('field')
            source=a.call('input',x,symbol,name)
            p=a.make('pair',(name,x))
            output=a.seq(x,symbol,a.call('result',x),a.make('list',(symbol,x)),a.make('set',(x,)),a.make('record',(p,)),p)
            return source,output
        x,u=pair(1);y,v=pair(2);z,w=pair(3)
        program=CL.derive(a,m,x,y,u,v)
        self.assertIs(CL.execute(a,m,program,z),w)
        self.assertEqual({w.kind,*(r.kind for r in w.args)},set(CL.KINDS))
        with self.assertRaises(Invalid):CL.derive(a,m,x,y,a.seq(a.atom(923),u),a.seq(a.atom(923),v))
        with self.assertRaises(Invalid):CL.execute(a,m,program,a.call('wrong',*z.args))
    def test_live_acquisition_and_exact_consumption(self):
        s=self.s;a=s.a;reports=s.history
        self.assertEqual([r.args[1].atom for r in reports],['certified','bounded','certified','certified','certified','certified','certified','bounded','bounded'])
        examples,entries=CL.catalogue_parts(CU.choice_catalogue(a,s.catalogue))
        self.assertEqual(len(examples),2);self.assertEqual(len(entries),1)
        self.assertIs(entries[0].args[2],reports[0].args[2]);self.assertIs(entries[0].args[3],reports[2].args[2])
        self.assertEqual([x['branch'] for x in ev(s,'construction_choice_acquired')],[2])
        self.assertEqual([x['branch'] for x in ev(s,'construction_choice_used')],[4,6])
        for cold,learned in ((3,4),(5,6)):
            self.assertIs(reports[cold].args[2],reports[learned].args[2])
            self.assertGreater(reports[cold].args[4].atom,reports[learned].args[4].atom)
            self.assertEqual(a.value(reports[learned].args[8])['construction_inherited_uses'],1)
        self.assertEqual([x['branch'] for x in ev(s,'construction_choice_proposed')],[4,6,8])
        self.assertEqual(a.value(reports[8].args[8])['construction_uses'],0)
        self.assertIs(reports[8].args[2],a.atom(None))
        self.assertTrue(all(x['initial_checked_tasks']==0 for x in s.events if x['status']=='curriculum_task_start'))
    def test_exact_resume_in_open_choice_and_completed_session(self):
        s=until(session(),opened);t=restore(s);off=len(s.events)
        self.assertTrue(opened(t))
        finish(s);finish(t)
        self.assertTrue(s.events[off:]==t.events,"resume event mismatch")
        self.assertEqual((s.m.paid,s.m.count),(t.m.paid,t.m.count))
        u=restore(s);self.assertTrue(u.done)
        s.a.m=t.a.m=u.a.m=None
        self.assertEqual(s.a.pack(s.snapshot()),t.a.pack(t.snapshot()))
        self.assertEqual(s.a.pack(s.snapshot()),u.a.pack(u.snapshot()))
    def test_catalogue_provenance_tamper_rejected(self):
        s=self.s;a=s.a;old=a.m;a.m=None
        try:
            ex,es=CL.catalogue_parts(CU.choice_catalogue(a,s.catalogue))
            rule,program,p,q=es[0].args
            bad=a.call('definition/choice-origin',rule,program,q,p)
            m=U.Meter(CONFIG['paid_cap'],time.monotonic()+100)
            with self.assertRaises(Invalid):CL.verify_catalogue(a,m,a.call('session/choices',a.seq(*ex),a.seq(bad)),32)
            # Same origin and guard, different executable: not an acquired object.
            guard,body,out=program.args
            wrong=a.call('definition/B-construction',guard,a.call('choice/project',a.seq()),out)
            bad=a.call('definition/choice-origin',rule,wrong,p,q)
            with self.assertRaises(Invalid):CL.verify_catalogue(a,m,a.call('session/choices',a.seq(*ex),a.seq(bad)),32)
        finally:a.m=old
if __name__=='__main__':unittest.main()
