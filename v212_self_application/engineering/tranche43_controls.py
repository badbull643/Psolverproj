"""CP43 exposed structural feedback controls; not a discovery benchmark."""
import unittest
from tranche42_controls import CONFIG,start,events,typ,inp,ref,lit,vec,service
from tranche2_controls import arena
from tranche3_controls import finish
from tranche6_controls import exact_resume
from psolve import base_objects as O,dependent_build as DB,completion_tasks as CT,completion_feedback as CF,scoped_proof as C,proof_rules as Q
from psolve.program_kernel import Invalid
from psolve.task_runtime import TaskRuntime

CFG=dict(CONFIG,completion_proof_routes=False,completion_feedback=True,construction_search=False,structural_self_optimization=False)

class FeedbackControls(unittest.TestCase):
    def test_generic_feedback_through_dependent_service(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False))
        data=a.make('record',(a.make('pair',(a.atom('field'),a.atom(17))),))
        identity=DB.service_definition(a,(typ(a,'object'),),(),inp(a,0),typ(a,'object'))
        datum=DB.service_task(a,anchor,identity,(data,))
        # Actually unresolved nonproof request: a service requiring an
        # unproved claim. A structural analysis may not replace this with
        # a different unchecked B result.
        bad=service(a,anchor,(anchor,),(inp(a,0),))
        q=CT.request(a,service(a,anchor,(datum,bad),(inp(a,0),inp(a,1))))
        outer=service(a,anchor,(q,),(inp(a,0),a.call('build/completion-information',ref(a,0)),a.call('build/completion-representation',ref(a,1))))
        e=start(a,m,outer,CFG)
        for _ in range(400):
            if any(j.waiting is not None and j.waiting.op==CF.REP for j in e.agenda.jobs.values()):break
            e.expand()
        else:self.fail('no guarded representation wait')
        exact_resume(e,1000);self.assertEqual(e.status,'evidence_candidate')
        r=e.tasks.memo[q];info=CF.info_task(a,r);rep=CF.rep_task(a,e.tasks.memo[info])
        self.assertEqual(e.tasks.memo[info].args[2].args[1].args,(bad,))
        self.assertEqual(e.tasks.memo[rep].args[2].args[1].args[0].args,(bad,))
        self.assertIs(r.args[2].args[1].args[0],e.tasks.memo[datum])
        self.assertNotIn(bad,e.tasks.memo);self.assertNotIn(anchor,e.tasks.memo)
        with self.assertRaises(Invalid):e.tasks.value_proof(rep)
        forged=a.call('task/result',q,r.args[1],r.args[2]);self.assertIs(forged,r)
        fake=a.call('task/result',q,a.atom(True),r.args[2])
        with self.assertRaises(Invalid):CF.parts(a,m,CF.info_task(a,fake),e.tasks.memo)
        other=C.task(a,Q.const(a,False),C.context(a,(Q.const(a,True),)))
        with self.assertRaises(Invalid):DB.scope_request(a,other,info)
        with self.assertRaises(Invalid):e.tasks.request(None,info)
        proof=e.tasks.memo[rep].args[2]
        forged=a.call('evidence/completion-representation',rep,a.call('representation/projection',a.seq(),proof.args[1].args[0]),*proof.args[2:])
        row=a.call('task/result',rep,CF.binding(a,rep,forged),forged)
        snap=e.tasks.snapshot()
        bad_snap=a.call('runtime/task-graph',snap.args[0],a.seq(*(row if x.args[0] is rep else x for x in snap.args[1].args)),*snap.args[2:])
        with self.assertRaises(Invalid):TaskRuntime.restore(a,m,CFG['frontier_states'],lambda _:None,bad_snap,strategy_config=CFG)

    def test_natural_bounded_debt_stays_bounded(self):
        a,m=arena();h=a.call('term/eq',Q.const(a,1),Q.const(a,1))
        t=C.task(a,a.call('term/and',h,Q.const(a,False)))
        e=finish(start(a,m,t,CFG),'unresolved')
        self.assertFalse(e.certificate)
        self.assertEqual(len(events(e,'completion_feedback_generated')),1)
        self.assertEqual(len(events(e,'completion_feedback_profile_checked')),2)
        self.assertEqual(len(events(e,'completion_feedback_revision_bounded')),1)
        self.assertFalse(events(e,'completion_feedback_proof_checked'))

    def test_actual_blocked_proof_feedback_and_new_executor(self):
        # Exposed control of a real bound: terminate the ordinary search
        # jobs for a true debt before they solve, leaving its actual
        # runtime bounded outcome. All subsequent analysis, construction,
        # execution, and proof checking run normally.
        a,m=arena();h=a.call('term/eq',Q.const(a,1),Q.const(a,1))
        g=a.call('term/or',h,Q.const(a,False));t=C.task(a,a.call('term/and',h,g))
        left=C.task(a,h);right=C.task(a,g)
        e=start(a,m,t,CFG)
        for _ in range(500):
            owner=next((j for j in e.agenda.jobs.values() if j.task is t and j.kind=='edge' and j.waiting is right and j.state.args[0].args[0].atom=='and-intro'),None)
            if owner is not None:break
            e.expand()
        else:self.fail('no actual partial inference wait')
        self.assertIn(left,e.tasks.memo)
        # Isolate this actual route, not a proof supplied by the fixture.
        for key in tuple(e.agenda.groups[t].jobs):
            j=e.agenda.jobs[key]
            if j is owner:continue
            if j.status=='waiting':
                ch=e.agenda.remove(j,cancel=True,wake=False);e.tasks.detach(key);e._orphan(ch)
            else:e.finish_job(j,'exposed control isolate route')
        for key in tuple(e.agenda.groups[right].jobs):
            j=e.agenda.jobs[key]
            self.assertNotEqual(j.status,'waiting');e.finish_job(j,'exposed control bound')
        self.assertIn(right,e.tasks.unresolved)
        # Keep the controlled original bound fixed for this experiment.
        e.fail_scope[right]=(0,10**9)
        # Wait for feedback admission, then isolate that experiment from
        # the pre-existing root cut producer (which can solve this control).
        for _ in range(20):
            if events(e,'completion_feedback_generated'):break
            e.expand()
        for key in tuple(e.agenda.groups[t].jobs):
            j=e.agenda.jobs[key]
            if j.state.op=='worklet/completion-feedback':continue
            if j.status=='waiting':
                ch=e.agenda.remove(j,cancel=True,wake=False);e.tasks.detach(key);e._orphan(ch)
            else:e.finish_job(j,'exposed control isolate feedback')
        for _ in range(2000):
            if e.status!='searching' or any(j.waiting is not None and j.waiting.op==CF.REP for j in e.agenda.jobs.values()):break
            e.expand()
        self.assertTrue(events(e,'completion_feedback_generated'))
        exact_resume(e,4000)
        self.assertEqual(e.status,'certificate_candidate')
        self.assertTrue(C.replay(a,m,t,e.certificate))
        revisions=events(e,'completion_feedback_revision')
        self.assertTrue(revisions);used=events(e,'completion_feedback_proof_checked')
        self.assertEqual(len(used),1)
        rec=a.unpack(used[0]['receipt']);definition=a.unpack(used[0]['definition'])
        self.assertIs(rec.args[2].args[1].args[0],e.tasks.memo[left])
        self.assertIs(C.claim_task(a,rec.args[2].args[1].args[1].args[0]),right)
        self.assertEqual(rec.args[2].args[1].args[1].args[0].op,'task/return')
        self.assertNotIn(right,e.tasks.memo)
        # Fresh execution on different B data and a new task, no prior memo.
        anchor=C.task(a,Q.const(a,False));data=a.make('list',(a.symbol('fresh'),a.atom(19)))
        identity=DB.service_definition(a,(typ(a,'object'),),(),inp(a,0),typ(a,'object'))
        datum=DB.service_task(a,anchor,identity,(data,));fresh=CT.request(a,service(a,anchor,(datum,),(inp(a,0),)))
        invoke=DB.service_task(a,anchor,definition,(anchor,fresh))
        z=finish(start(a,m,invoke,CFG),'evidence_candidate')
        self.assertIs(z.tasks.memo[invoke].args[1].args[0],z.tasks.memo[fresh])
        self.assertNotIn(rec.args[0],z.tasks.memo)

if __name__=='__main__':unittest.main()
