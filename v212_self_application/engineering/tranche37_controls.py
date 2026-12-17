"""Exposed demand-guided construction, no supplied mathematical solutions."""
import collections,time,unittest
from psolve import goal_construction as GD,construction_learning as CL,curriculum as CU,base_objects as O,elementary as E
from psolve.program_kernel import Invalid
from tranche36_controls import CONFIG as PREVIOUS,arena,row,until,ev
CONFIG=dict(PREVIOUS,goal_construction=True,frontier_states=3000)
DATA=dict(schema=CU.SCHEMA,branch_paid_cap=8_000_000,branch_steps=10000,tasks=[
    row('train','exists(x, integers(), (x+17)*13==260)'),
    row('validate','exists(x, integers(), (x+19)*11==242)'),
    row('transfer','exists(x, integers(), (x+23)*7==189)'),
    row('transfer','exists(x, integers(), (x+31)*13==99)')])
def session(config=CONFIG):
    a,m=arena();a.m=m
    return CU.Curriculum(a,m,config,CU.plan(a,DATA),selective=True,portfolio_experiments=False,economic_experiments=False)
def finish(s,discard=False):
    for _ in range(100000):
        if s.done:return s
        s.advance()
        if discard:s.events.clear()
    raise AssertionError('goal session did not terminate')
def restore(s,mutate=None):
    a=s.a;old=a.m;a.m=None
    try:
        snapshot=s.snapshot()
        wire=a.pack(mutate(a,snapshot) if mutate else snapshot)
    finally:a.m=old
    b,n=arena();q=CU.plan(b,DATA)
    t=CU.Curriculum.restore(b,n,s.config,q,b.unpack(wire),selective=True,portfolio_experiments=False,economic_experiments=False)
    n.paid=s.m.paid;n.count=collections.Counter(s.m.count);t.attach_meter()
    return t
def opened(s):
    return s.index==0 and s.active is not None and any(k in s.active.agenda.jobs for k in s.active.goal_choices.offers)
def summarize(s):
    a=s.a;old=a.m;a.m=None
    try:
        result=[]
        for i,r in enumerate(s.history):
            t=a.value(r.args[8])
            result.append(dict(branch=i,role=r.args[0].args[0].atom,arm=r.args[0].args[2].atom,status=r.args[1].atom,paid=r.args[4].atom,
                **{k:v for k,v in t.items() if k.startswith(('goal_construction','construction_'))}))
        return dict(branches=result,paid=s.m.paid,ticks=s.ticks)
    finally:a.m=old

class GoalConstructionControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s=finish(session())
        cls.baseline=finish(session(dict(CONFIG,goal_construction=False)),discard=True)
    def test_single_episode_and_transfer_without_existing_examples(self):
        s=self.s;a=s.a;r=s.history
        self.assertEqual([x.args[1].atom for x in r],['certified','bounded','certified','certified','certified','certified','bounded','bounded'])
        self.assertTrue(all(x.args[1].atom=='bounded' for x in self.baseline.history))
        examples,entries=CL.catalogue_parts(CU.choice_catalogue(a,s.catalogue))
        self.assertEqual(len(examples),1);self.assertEqual(len(entries),1)
        e=entries[0];self.assertEqual(e.op,'definition/choice-origin-single');self.assertIs(e.args[2],r[0].args[2])
        self.assertEqual([x['branch'] for x in ev(s,'goal_construction_used')],[0,2,4])
        self.assertEqual([x['branch'] for x in ev(s,'construction_choice_used')],[3,5])
        self.assertEqual([x['branch'] for x in ev(s,'construction_choice_acquired')],[0,2,4])
        for cold,candidate in ((2,3),(4,5)):
            self.assertIs(r[cold].args[2],r[candidate].args[2])
            self.assertGreater(r[cold].args[4].atom,r[candidate].args[4].atom)
        self.assertTrue(all(a.value(x.args[8])['construction_uses']==a.value(x.args[8])['goal_construction_uses']==0 for x in r[-2:]))
        self.assertEqual(len(ev(s,'goal_construction_blocked'))>0,True)
        self.assertTrue(all(x['initial_checked_tasks']==0 for x in s.events if x['status']=='curriculum_task_start'))
    def test_typed_boundary_and_full_constructor_choices(self):
        a,m=arena();t=CU.plan(a,DATA).args[0].args[0].args[1]
        d=GD.proof_demand(a,m,t)
        self.assertEqual({p.args[1].atom for p in d.args[2].args},{'term/'+h for h,(ins,out) in E.SIGNATURES.items() if out=='N'})
        self.assertEqual(len(d.args[1].args),3)
        rows=GD.plans(a,m,d)
        self.assertEqual(len(rows.args),216)
        for x in rows.args:self.assertIs(GD.verify_code(a,m,d,x.args[0]),x.args[1])
        # Non-mathematical B data use the same typed recursive constructor planner.
        x=a.make('list',(a.atom('a'),));y=a.make('record',(a.make('pair',(a.atom('b'),a.atom(True))),))
        z=a.symbol('data');source=a.call('objects',x,y,z)
        ty=a.symbol('B');pair=a.symbol('pair')
        seeds=a.seq(*(a.call('goal/source',a.datum((i,)),ty) for i in (1,2,3)))
        grammar=a.seq(a.call('goal/production',a.symbol('pair'),a.atom(None),a.seq(ty,ty),pair),
                      a.call('goal/production',a.symbol('tuple'),a.atom(None),a.seq(pair,ty),ty),
                      a.call('goal/production',a.symbol('apply'),a.symbol('object/compose'),a.seq(ty,ty),ty))
        d=a.call('goal/demand',source,seeds,grammar,ty)
        plans=GD.plans(a,m,d)
        expected=a.seq(a.make('pair',(x,y)),z)
        found=next(r for r in plans.args if r.args[1] is expected)
        self.assertIs(GD.verify_code(a,m,d,found.args[0]),expected)
        bad=a.call('choice/make',a.symbol('apply'),a.seq(a.call('choice/head',a.symbol('foreign')),a.call('choice/project',a.datum((1,))),a.call('choice/project',a.datum((2,)))))
        with self.assertRaises(Invalid):GD.verify_code(a,m,d,bad)
    def test_origin_cursor_and_checkpoint(self):
        s=until(session(),opened);t=restore(s);off=len(s.events)
        self.assertTrue(opened(t))
        finish(s);finish(t)
        self.assertTrue(s.events[off:]==t.events,'goal resume events changed')
        self.assertEqual((s.m.paid,s.m.count),(t.m.paid,t.m.count))
        u=restore(s);self.assertTrue(u.done)
        s.a.m=t.a.m=u.a.m=None
        wire=s.a.pack(s.snapshot())
        self.assertTrue(wire==t.a.pack(t.snapshot()))
        self.assertTrue(wire==u.a.pack(u.snapshot()))
        a=s.a;m=s.m
        ex,entries=CL.catalogue_parts(CU.choice_catalogue(a,s.catalogue));entry,=entries
        rule,prog,proof,use=entry.args;o,r=use.args
        wrong=a.call('goal/offer',*o.args[:-1],a.atom(o.args[-1].atom+1))
        bad=a.call('definition/choice-origin-single',rule,prog,proof,a.call('goal/use',wrong,r))
        with self.assertRaises(Invalid):CL.verify_catalogue(a,m,a.call('session/choices',a.seq(*ex),a.seq(bad)),32)

if __name__=='__main__':unittest.main()
