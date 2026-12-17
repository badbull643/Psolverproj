"""Exposed structural revision acceptance; fixtures are not mathematical inputs to a discovery run."""
import unittest,collections
from tranche36_controls import arena,row,ev
from tranche38_controls import copy_session
from tranche3_controls import finish
from psolve import construction_revision as RV,construction_composition as CO,goal_construction as GD,dependent_build as DB,base_objects as O,scoped_proof as C,proof_rules as Q,curriculum as CU
from psolve.discovery import Discovery
from psolve.program_kernel import Invalid
from tranche40_controls import CFG

def generic(a,m):
    typ=a.call('type/object');tag=a.symbol('object/tag')
    pair=a.make('pair',(a.atom('key'),a.atom(42)))
    src=a.seq(a.call('object/branch',a.atom('a'),a.make('list',(pair,))),a.make('set',(tag,)),a.make('record',(pair,)))
    # Pure callable interface examples, not acquired mathematical origins.
    # Both types are all B objects. The generic compiler never evaluates data.
    ps=a.seq(a.seq(a.atom(0)),a.seq(a.atom(1)))
    def callable_row(kind):
        code=a.call('choice/make',a.symbol(kind),a.seq(*(a.call('choice/project',p) for p in ps.args)))
        d,slots,result=CO.lift(a,m,code,src,typ)
        return a.call('compose/callable',a.call('control/origin',a.symbol(kind)),d,slots,code)
    rows=a.seq(callable_row('tuple'),callable_row('list'))
    seed=tuple(a.call('goal/source',a.seq(a.atom(i)),a.symbol('B')) for i in range(3))
    grammar=a.seq(a.call('goal/production',a.symbol('tuple'),a.atom(None),a.seq(a.symbol('B'),a.symbol('B')),a.symbol('B')))
    d=a.call('goal/demand',src,a.seq(*seed),grammar,a.symbol('B'));anchor=C.task(a,Q.const(a,False))
    tree=next(CO.trees(a,m,tuple(x.args[0] for x in seed),rows.args))
    plan=CO.compile_plan(a,m,anchor,d,tree,rows,typ)
    return typ,src,rows,d,anchor,plan

# Exact CP40 exposed input prefix; the fixture pauses at first actual revision.
DATA=dict(schema=CU.SCHEMA,branch_paid_cap=4_000_000,branch_steps=6000,tasks=[
    row('train','exists(x, integers(), x+37==92)'),
    row('train','exists(x, integers(), 19*x==437)'),
    row('validate','exists(x, integers(), (x+23)*17==1547)'),
    row('transfer','exists(x, integers(), 331==17*x+8)')])
LIVE=dict(CFG,construction_learning=True,construction_composition=True,goal_construction=True,construction_revision=True,
          construction_search=True,structural_reasoning=True,structural_self_optimization=True,construction_policy_economics=True,
          structural_representation_optimization=True,structural_strategy_composition=True,strategy_recursive_tasks=True,strategy_episode_width=0,
          syntax_terms=400,syntax_cost=1,proof_steps=48,frontier_states=2400,library_cap=64,paid_cap=55_000_000)

class RevisionControls(unittest.TestCase):
    def test_generic_source_and_recursive_interface_revision(self):
        a,m=arena();a.m=m;typ,src,rows,d,anchor,parent=generic(a,m)
        paths=tuple(x.args[0] for x in d.args[1].args);profile=RV.support_profile(a,m,parent.args[0],paths)
        root=profile.args[0]
        self.assertEqual(root.args[1].atom,'conditional-route')
        self.assertEqual(set(root.args[2].args[0].args),set(paths))
        self.assertEqual(len(root.args[3].args),len(paths))
        variants=RV.variants(a,m,d,typ);self.assertGreater(len(variants),1)
        self.assertTrue(any(len(x.args[0].args)>1 for v in variants[1:] for x in v.args[1].args))
        candidates=RV.candidates(a,m,d,parent,rows,typ,CO.trees,lambda v,t:CO.compile_plan(a,m,anchor,v,t,rows,typ))
        self.assertTrue(candidates.args)
        self.assertTrue(any(x.args[0] is not d for x in candidates.args))
        self.assertTrue(any(x.args[1].args[0].args[0] is not parent.args[0].args[0] for x in candidates.args))
        self.assertNotIn(parent.args[2],{x.args[1].args[2] for x in candidates.args})
        v,p=next(x.args for x in candidates.args if x.args[0] is not d)
        q=p.args[1];engine=Discovery(a,m,q,CFG);engine.initialize();finish(engine,'evidence_candidate')
        r=engine.tasks.memo[q];value=CO.checked_service(a,m,r,q,engine.tasks.memo)
        self.assertIs(value,CO.checked_service(a,m,r,q,CO.portable_service(a,m,r)))
        self.assertNotIn(anchor,engine.tasks.memo)
        self.assertGreater(len(engine.tasks.memo),1)
        with self.assertRaises(Invalid):engine.tasks.value_proof(q)
    @classmethod
    def setUpClass(cls):
        a,m=arena();a.m=m
        s=CU.Curriculum(a,m,LIVE,CU.plan(a,DATA),selective=True,portfolio_experiments=False,economic_experiments=False)
        for _ in range(16000):
            if s.active is not None and s.active.composed_choices.revisions:break
            if s.done:raise AssertionError('no live revision')
            s.advance()
        else:raise AssertionError('no live revision before bound')
        cls.s=s
    def test_live_blocked_observation_and_provenance(self):
        s=self.s;e=s.active;a=e.a;b=e.composed_choices
        space=next(iter(b.revisions.values()));obs=space.args[4];p=obs.args[0]
        self.assertIs(b.retired[p.args[6]],p)
        self.assertIs(e.tasks.unresolved[p.args[7].args[2].args[obs.args[1].atom]],obs.args[3])
        self.assertIs(CO.verify_observation(a,e.m,obs,space.args[0],space.args[2]),p)
        self.assertTrue(any(j.lane=='compose-revision' for j in e.agenda.jobs.values()))
        d,plan=space.args[3].args[0].args
        idx=a.call('compose/revised-index',obs,a.atom(0))
        CO.origin_plan(a,e.m,space.args[0],d,space.args[2],plan,idx)
        bad=a.call('compose/revised-index',obs,a.atom(len(space.args[3].args)))
        with self.assertRaises(Invalid):CO.origin_plan(a,e.m,space.args[0],d,space.args[2],plan,bad)
        bad_obs=a.call('compose/observation',*obs.args[:4],a.seq())
        with self.assertRaises(Invalid):CO.verify_observation(a,e.m,bad_obs,space.args[0],space.args[2])
        with self.assertRaises(Invalid):CO.Book.restore(a,e.m,True,b.snapshot(),e.tasks.memo,e.agenda,e.choices.entries)
    def test_live_revision_exact_resume(self):
        s=self.s;t=copy_session(s,DATA);offset=len(s.events)
        for _ in range(80):s.advance();t.advance()
        self.assertEqual(s.events[offset:],t.events)
        self.assertEqual((s.m.paid,s.m.count),(t.m.paid,t.m.count))
        a,b=s.a,t.a;a.m=b.m=None
        try:self.assertEqual(a.pack(s.snapshot()),b.pack(t.snapshot()))
        finally:s.attach_meter();t.attach_meter()
if __name__=='__main__':unittest.main()
