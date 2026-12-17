"""Exposed controlled routes, deliberately wrong partials; no answer supplied."""
import unittest
from tranche45_controls import CFG
from tranche44_controls import discard
from tranche42_controls import start,events
from tranche2_controls import arena
from tranche6_controls import exact_resume
from psolve import body_feedback as BF,goal_construction as GD,construction_learning as CL
from psolve import scoped_proof as C,terms as T
from psolve.program_kernel import Invalid

CONFIG=dict(CFG,body_feedback=True)

def fixture():
    a,m=arena();x=T.var('x')
    t=C.task(a,a.term(T.exists(x,T.integers(None,None),((x+3)*5)-7==48)))
    e=start(a,m,t,CONFIG)
    p=next(j for j in e.agenda.jobs.values() if j.task is t and j.lane=='primitive')
    for v in (T.wrap(48)+7,T.wrap(5)*3):
        assert e.try_rule(p,'exists-intro',(a.term(v),))
    for k in tuple(e.agenda.groups[t].jobs):
        j=e.agenda.jobs[k]
        if j.kind!='edge':discard(e,j,'exposed isolate two incorrect partials')
    return e

def obtain():
    e=fixture()
    for _ in range(9000):
        if events(e,'goal_revision_generated'):return e
        if e.status!='searching':break
        e.expand()
    raise AssertionError('no revision: '+e.status)

class BodyControls(unittest.TestCase):
    def test_checked_constraint_and_portable_replay(self):
        e=obtain();a,m,t=e.a,e.m,e.root_task
        s=e.goal_choices.revisions[t];d=s.args[1]
        self.assertEqual(d.op,'goal/body-demand')
        BF.live(a,m,t,d,e.tasks.memo,e.frontier)
        base,values,traces=BF.parts(a,m,t,d)
        self.assertEqual(len(traces),2)
        self.assertTrue(s.args[2].args)
        self.assertIs(BF.candidates(a,m,t,d),s.args[2])
        for r in s.args[2].args:
            self.assertIs(GD.recipe_value(a,m,t,d,r.args[0]),r.args[1])
            self.assertNotIn(r.args[1],values)
            with self.assertRaises(Invalid):GD.verify_code(a,m,base,r.args[0])
        prior,trace=d.args
        with self.assertRaises(Invalid):BF.parts(a,m,t,a.call('goal/body-demand',prior,a.seq(trace.args[0],trace.args[0])))
        with self.assertRaises(Invalid):BF.live(a,m,t,d,{})
        # Exact resume while generated space is live.
        exact_resume(e,1)
        for k in tuple(e.agenda.groups[t].jobs):
            j=e.agenda.jobs[k]
            if j.lane!='goal-revision':discard(e,j,'exposed isolate checked body revision')
        for _ in range(9000):
            if any(j.lane=='goal-revision' and j.kind=='edge' for j in e.agenda.jobs.values()):break
            e.expand()
        else:self.fail('no revision edge')
        exact_resume(e,2)
        for _ in range(9000):
            if e.status!='searching':break
            e.expand()
        self.assertEqual(e.status,'certificate_candidate')
        self.assertTrue(C.replay(a,m,t,e.certificate))
        use=next(u for u in e.goal_choices.used.values() if u.args[0].args[1] is d)
        self.assertTrue(GD.use_parts(a,m,use))
        entry=next(z for z in e.choices.entries if z.op=='definition/choice-origin-single' and z.args[3] is use)
        CL.verify_catalogue(a,m,e.choices.catalogue(),64)
        # Exposed isolated transfer to the same dataflow on new inputs.
        x=T.var('x');q=C.task(a,a.term(T.exists(x,T.integers(None,None),((x+4)*6)-5==73)))
        z=start(a,m,q,CONFIG);z.choices.inherit(e.choices.catalogue())
        p=next(j for j in z.agenda.jobs.values() if j.task is q and j.lane=='primitive')
        proposals=[v for ent,v in z.choices.candidates(q) if ent is entry]
        self.assertTrue(proposals)
        self.assertTrue(z.try_rule(p,'exists-intro',proposals[0].args,choice=entry))
        for k in tuple(z.agenda.groups[q].jobs):
            j=z.agenda.jobs[k]
            if j.lane!='choice':discard(z,j,'exposed isolate acquired choice')
        for _ in range(9000):
            if z.status!='searching':break
            z.expand()
        self.assertEqual(z.status,'certificate_candidate')
        self.assertTrue(C.replay(a,m,q,z.certificate))

if __name__=='__main__':unittest.main()
