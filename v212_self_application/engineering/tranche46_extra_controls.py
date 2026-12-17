"""Additional exposed checks on frozen CP46; never part of the candidate."""
import unittest
from tranche46_controls import CONFIG
from tranche44_controls import discard
from tranche42_controls import start,events
from tranche2_controls import arena
from psolve import body_feedback as BF,goal_construction as GD,scoped_proof as C,terms as T
from psolve.program_kernel import Invalid

def isolate(body,partials):
    a,m=arena();x=T.var('x');t=C.task(a,a.term(T.exists(x,T.integers(None,None),body(x))))
    e=start(a,m,t,CONFIG)
    p=next(j for j in e.agenda.jobs.values() if j.task is t and j.lane=='primitive')
    for v in partials:assert e.try_rule(p,'exists-intro',(a.term(v),))
    for k in tuple(e.agenda.groups[t].jobs):
        j=e.agenda.jobs[k]
        if j.kind!='edge':discard(e,j,'exposed isolate incorrect partial interfaces')
    for _ in range(9000):
        if events(e,'goal_revision_generated'):return e
        if e.status!='searching':break
        e.expand()
    raise AssertionError('no revision: '+e.status)

class ExtraControls(unittest.TestCase):
    def test_other_relation_side_and_operand_order(self):
        e=isolate(lambda x:T.wrap(19)==44-x*5,(T.wrap(19)+44,T.wrap(44)*5))
        t=e.root_task;a=e.a;m=e.m;s=e.goal_choices.revisions[t]
        self.assertEqual(s.args[1].op,'goal/body-demand')
        BF.live(a,m,t,s.args[1],e.tasks.memo,e.frontier)
        for k in tuple(e.agenda.groups[t].jobs):
            j=e.agenda.jobs[k]
            if j.lane!='goal-revision':discard(e,j,'exposed isolate revised route')
        for _ in range(9000):
            if e.status!='searching':break
            e.expand()
        self.assertEqual(e.status,'certificate_candidate')
        self.assertTrue(C.replay(a,m,t,e.certificate))
        self.assertTrue(any(u.args[0].args[1] is s.args[1] for u in e.goal_choices.used.values()))

    def test_repeated_hole_outside_adapter(self):
        e=isolate(lambda x:x+x+4==20,(T.wrap(20)+4,T.wrap(20)*4))
        t=e.root_task;s=e.goal_choices.revisions[t]
        self.assertEqual(s.args[1].op,'goal/revision-demand') # fallback, not body evidence
        with self.assertRaises(Invalid):BF.coordinates(e.a,e.m,s.args[1].args[0])

if __name__=='__main__':unittest.main()
