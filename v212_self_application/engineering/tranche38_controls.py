"""CP38 exposed composition controls; never a blind discovery test."""
import collections,json,time,unittest
from psolve import construction_composition as CO,construction_learning as CL,curriculum as CU,dependent_build as DB,scoped_proof as C,proof_rules as Q,goal_construction as GD
from psolve.program_kernel import Invalid
from psolve import information_tasks as I,representation_tasks as RP
from psolve.proof_frontier import ProofFrontier
from tranche37_controls import CONFIG as PREVIOUS,finish,summarize
from tranche36_controls import arena,row,ev
from tranche3_controls import start,finish as live_finish
CONFIG=dict(PREVIOUS,construction_composition=True)
DATA=dict(schema=CU.SCHEMA,branch_paid_cap=8_000_000,branch_steps=10000,tasks=[
    row('train','exists(x, integers(), 13*x==273)'),
    row('train','exists(x, integers(), ((x*31)*37)*41==5314051)'),
    row('validate','exists(x, integers(), 43*((x*47)*53)==13603351)'),
    row('transfer','exists(x, integers(), (59*(61*x))*67==31588423)'),
    row('transfer','exists(x, integers(), (71*(73*x))*79=='+str(137*71*73*79+1)+')')])
def session(config=CONFIG,data=DATA):
    a,m=arena();a.m=m
    return CU.Curriculum(a,m,config,CU.plan(a,data),selective=True,portfolio_experiments=False,economic_experiments=False)
def copy_session(s,data=DATA):
    a=s.a;old=a.m;a.m=None
    try:wire=a.pack(s.snapshot())
    finally:a.m=old
    b,n=arena();q=CU.plan(b,data)
    t=CU.Curriculum.restore(b,n,s.config,q,b.unpack(wire),selective=True,portfolio_experiments=False,economic_experiments=False)
    n.paid=s.m.paid;n.count=collections.Counter(s.m.count);t.attach_meter()
    return t
def waiting(s):
    return s.index==2 and s.active is not None and any(j.lane=='compose' and j.kind=='producer' and j.status=='waiting' for j in s.active.agenda.jobs.values())
def until_wait(s):
    for _ in range(30000):
        if waiting(s):return s
        if s.done:break
        s.advance()
    raise AssertionError('no composed service wait')
class CompositionControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Pause with a genuine nested service request, not a mock receipt.
        cls.s=until_wait(session())
        cls.resumed=copy_session(cls.s)
        cls.offset=len(cls.s.events)
        finish(cls.s);finish(cls.resumed)
        cls.baseline=finish(session(dict(CONFIG,construction_composition=False)),discard=True)
    def test_composed_acquisition_and_cross_shape_transfer(self):
        s=self.s;a=s.a;old=a.m;a.m=None
        try:
            self.assertEqual([r.args[1].atom for r in s.history],['certified','bounded','certified','bounded','certified','bounded','certified','bounded','bounded'])
            self.assertEqual([r.args[1].atom for r in self.baseline.history],['certified']+['bounded']*8)
            examples,entries=CL.catalogue_parts(CU.choice_catalogue(a,s.catalogue))
            self.assertEqual([e.op for e in entries],['definition/choice-origin-single','definition/choice-origin-composed'])
            self.assertEqual(len(examples),2)
            self.assertEqual([e['branch'] for e in ev(s,'construction_composition_used')],[2,4,6])
            uses=[a.unpack(e['event']['evidence']) for e in ev(s,'construction_composition_used')]
            for use,expected in zip(uses,[(entries[0],)*3,(entries[1],),(entries[1],)]):
                offer,record=use.args
                self.assertEqual(offer.args[3].args[3].args,expected)
                self.assertEqual(len(offer.args[5].args[2].args[1].args),len(expected))
                scratch,check=arena()
                CO.use_parts(scratch,check,scratch.unpack(a.pack(use)),scratch.unpack(a.pack(a.seq(*entries))).args)
            self.assertTrue(all(x['initial_checked_tasks']==0 for x in s.events if x['status']=='curriculum_task_start'))
            for cold,carried in ((3,4),(5,6)):
                self.assertGreater(s.history[cold].args[4].atom,s.history[carried].args[4].atom)
            self.assertGreater(a.value(s.history[-1].args[8])['composition_offers'],0)
            self.assertEqual(a.value(s.history[-1].args[8])['composition_uses'],0)
            self.assertIs(s.history[-1].args[2],a.atom(None))
        finally:a.m=old
    def test_resume_and_origin_custody(self):
        s,t=self.s,self.resumed
        self.assertTrue(s.events[self.offset:]==t.events,'composition resume events differ')
        self.assertEqual((s.m.paid,s.m.count),(t.m.paid,t.m.count))
        u=copy_session(s);self.assertTrue(u.done)
        a=s.a;a.m=t.a.m=u.a.m=None
        self.assertTrue(a.pack(s.snapshot())==t.a.pack(t.snapshot())==u.a.pack(u.snapshot()))
        ex,es=CL.catalogue_parts(CU.choice_catalogue(a,s.catalogue))
        rule,program,p,use=es[1].args;offer,record=use.args
        bad=a.call('compose/offer',*offer.args[:4],a.atom(offer.args[4].atom+1),*offer.args[5:])
        wrong=a.call('definition/choice-origin-composed',rule,program,p,a.call('compose/use',bad,record))
        for entries in ((es[0],wrong),(es[1],)):
            with self.assertRaises(Invalid):CL.verify_catalogue(a,s.m,a.call('session/choices',a.seq(*ex),a.seq(*entries)),32)
    def test_general_B_data_across_typed_service(self):
        a,m=arena()
        def episode(n):
            x=a.atom(n);y=a.symbol('generic/tag');z=a.atom('field'+str(n))
            s=a.call('object/source',x,y,z);p=a.make('pair',(z,x))
            return s,a.seq(x,y,a.call('object/result',x),a.make('list',(y,x)),a.make('set',(x,)),a.make('record',(p,)),p)
        x,u=episode(1);y,v=episode(2);z,w=episode(3)
        code=CL.derive(a,m,x,y,u,v).args[1]
        d,slots,rehearsed=CO.lift(a,m,code,x,a.call('type/object'))
        self.assertIs(rehearsed,u)
        anchor=C.task(a,Q.const(a,False))
        q=DB.service_task(a,anchor,d,tuple(GD.at(z,tuple(i.atom for i in path.args)) for path in slots.args))
        e=live_finish(start(a,m,q),'evidence_candidate')
        self.assertIs(e.tasks.memo[q].args[1].args[0],w)
        self.assertEqual({w.kind,*(r.kind for r in w.args)},set(CL.KINDS))
        self.assertNotIn(anchor,e.tasks.memo)
        with self.assertRaises(Invalid):e.tasks.value_proof(q)
class InformationControls(unittest.TestCase):
    def test_distinct_witness_edges_have_structural_information_profiles(self):
        # Exposed small legal frontier; the actual large live graph may
        # decline the bounded profile. These are open proof debts, not
        # counterexamples, semantic domain assignments, or proved facts.
        a,m=arena();root=CU.plan(a,DATA).args[0].args[0].args[1]
        f=ProofFrontier(a,m,64)
        for n in (1,2):
            p=(Q.const(a,n),)
            needs=C.checked_premises(a,m,root,'exists-intro',p)
            f.append(root.args[0],'exists-intro',p,tuple(t.args[0] for t in needs))
        g=f.snapshot();edges=g.args[0].args
        blocked=a.seq(*(a.call('information/blocked',e,a.atom(1),a.atom('all available bounded alternatives exhausted')) for e in edges))
        q=a.call('task/information',root,g,blocked,a.seq(),a.seq())
        p=I.compute(a,m,q,{})
        self.assertEqual(p.args[3].args[2].atom,'different-observed-debt')
        r=a.call('task/result',q,I.binding(a,q,p),p)
        rp=RP.task(a,r);memo={q:r};value=RP.compute(a,m,rp,memo)
        self.assertIsNotNone(RP.binding(a,rp,value))
        bad=a.call('task/information',root,g,a.seq(blocked.args[0],blocked.args[0]),a.seq(),a.seq())
        with self.assertRaises(Invalid):I.parts(a,bad)
if __name__=='__main__':unittest.main()
