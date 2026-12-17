"""Exposed CP45 engineering controls; supplied partials, never a supplied answer."""
import unittest
from tranche44_controls import CFG as PREV,discard
from tranche42_controls import start,events
from tranche2_controls import arena
from tranche6_controls import exact_resume
from psolve import goal_revision as GR,goal_construction as GD,construction_learning as CL
from psolve import scoped_proof as C,terms as T,proof_rules as Q
from psolve.program_kernel import Invalid

CFG=dict(PREV,goal_revision=True,goal_construction=True,construction_learning=True)

def fixture(target=10):
    a,m=arena();x=T.var('x')
    t=C.task(a,a.term(T.exists(x,T.integers(None,None),x+2==target)))
    e=start(a,m,t,CFG)
    return e

def controlled():
    e=fixture();a=e.a;t=e.root_task
    producer=next(j for j in e.agenda.jobs.values() if j.task is t and j.lane=='primitive')
    for value in (a.term(T.wrap(10)+2),a.term(T.wrap(2)+2)):
        assert e.try_rule(producer,'exists-intro',(value,))
    for key in tuple(e.agenda.groups[t].jobs):
        j=e.agenda.jobs[key]
        if j.kind!='edge':discard(e,j,'exposed isolate two incorrect partial constructions')
    return e

class RevisionControls(unittest.TestCase):
    def test_live_new_witness_recipe_and_named_replay(self):
        e=controlled();a,m,t=e.a,e.m,e.root_task
        for _ in range(6000):
            if events(e,'goal_revision_generated'):break
            if e.status!='searching':self.fail('no actual revision demand: '+e.status)
            e.expand()
        else:self.fail('no actual revision demand')
        space=e.goal_choices.revisions[t];d=space.args[1]
        self.assertEqual(len(d.args[1].args),2)
        _,values,_=GR.parts(a,m,t,d)
        self.assertNotEqual(values[0],values[1])
        self.assertTrue(space.args[2].args)
        for code,value in (r.args for r in space.args[2].args):
            self.assertIs(GD.recipe_value(a,m,t,d,code),value)
            with self.assertRaises(Invalid):GD.verify_code(a,m,d.args[0],code)
        # Test checkpoint at the live generated-space boundary and continue.
        exact_resume(e,1)
        for _ in range(2000):
            if any(j.lane=='goal-revision' and j.kind=='edge' for j in e.agenda.jobs.values()):break
            e.expand()
        else:self.fail('no live revision edge')
        exact_resume(e,3)
        for _ in range(6000):
            if e.status!='searching':break
            e.expand()
        self.assertEqual(e.status,'certificate_candidate')
        self.assertTrue(C.replay(a,m,t,e.certificate))
        self.assertTrue(events(e,'goal_revision_used'))
        used=next(u for u in e.goal_choices.used.values() if u.args[0].args[1] is d)
        self.assertNotIn(used.args[0].args[2].args[1],values)
        self.assertTrue(e.choices.entries)
        entry=next(z for z in e.choices.entries if z.op=='definition/choice-origin-single' and z.args[3] is used)
        CL.verify_catalogue(a,m,e.choices.catalogue(),64)
        # Independent fresh same-shaped task: the learnt construction produces
        # a proposed witness, then ordinary proof checking must settle it.
        x=T.var('x');fresh=C.task(a,a.term(T.exists(x,T.integers(None,None),x+3==13)))
        payload=CL.execute(a,m,entry.args[1],fresh.args[0])
        z=start(a,m,fresh,CFG)
        z.choices.inherit(e.choices.catalogue())
        p=next(j for j in z.agenda.jobs.values() if j.task is fresh and j.lane=='primitive')
        for ent,proposal in z.choices.candidates(fresh):
            if ent is entry:
                self.assertIs(proposal,payload);self.assertTrue(z.try_rule(p,'exists-intro',proposal.args,choice=ent));break
        else:self.fail('no acquired fresh construction proposal')
        for k in tuple(z.agenda.groups[fresh].jobs):
            j=z.agenda.jobs[k]
            if j.lane!='choice':discard(z,j,'exposed isolate acquired choice')
        for _ in range(2000):
            if z.status!='searching':break
            z.expand()
        self.assertEqual(z.status,'certificate_candidate')
        self.assertTrue(C.replay(a,m,fresh,z.certificate))
        self.assertTrue(events(z,'construction_choice_used'))

    def test_guard_and_natural_false_no_certificate(self):
        e=controlled();a,m=e.a,e.m
        for _ in range(6000):
            if events(e,'goal_revision_generated'):break
            e.expand()
        else:self.fail('missing revision')
        d=e.goal_choices.revisions[e.root_task].args[1]
        o=d.args[1].args[0]
        fake=a.call('goal/revision-demand',d.args[0],a.seq(o,o))
        with self.assertRaises(Invalid):GR.parts(a,m,e.root_task,fake)
        with self.assertRaises(Invalid):GR.live(a,m,e.root_task,d,{})
        x=T.var('x');false=C.task(a,a.term(T.exists(x,T.integers(0,2),x+2==10)))
        z=start(a,m,false,CFG)
        for _ in range(6000):
            if z.status!='searching':break
            z.expand()
        self.assertIsNone(z.certificate)

if __name__=='__main__':unittest.main()
