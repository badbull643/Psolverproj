"""CP44 exposed controls, not independent mathematical discovery."""
import unittest
from tranche43_controls import CFG as PREV
from tranche42_controls import start,events,typ,inp,ref,service
from tranche2_controls import arena
from tranche3_controls import finish
from tranche6_controls import exact_resume
from psolve import base_objects as O, dependent_build as DB, completion_tasks as CT
from psolve import completion_feedback as CF, completion_population as PF, scoped_proof as C, proof_rules as Q, terms as T
from psolve.program_kernel import Invalid
from psolve.task_runtime import TaskRuntime

CFG=dict(PREV,population_feedback=True)

def discard(e,j,why):
    if j.status=='waiting':
        ch=e.agenda.remove(j,cancel=True,wake=False);e.tasks.detach(j.key);e._orphan(ch)
    else:e.finish_job(j,why)

class PopulationControls(unittest.TestCase):
    def test_heterogeneous_population_shared_debt_not_merged(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False))
        identity=DB.service_definition(a,(typ(a,'object'),),(),inp(a,0),typ(a,'object'))
        data=(a.make('record',(a.make('pair',(a.atom('k'),a.atom(7))),)),a.make('list',(a.symbol('other'),a.atom(2))))
        d0,d1=(DB.service_task(a,anchor,identity,(x,)) for x in data)
        bad=service(a,anchor,(anchor,),(inp(a,0),))
        q0,q1=(CT.request(a,service(a,anchor,(d,bad),(inp(a,0),inp(a,1)))) for d in (d0,d1))
        outer=service(a,anchor,(q0,q1),(inp(a,0),inp(a,1),a.call('build/completion-population',a.call('build/tuple',a.seq(ref(a,0),ref(a,1))))))
        e=start(a,m,outer,CFG)
        for _ in range(300):
            if any(j.waiting is not None and j.waiting.op==PF.KIND for j in e.agenda.jobs.values()):break
            e.expand()
        else:self.fail('no actual population subtask')
        exact_resume(e,1000);self.assertEqual(e.status,'evidence_candidate')
        q=PF.request(a,anchor,(e.tasks.memo[q0],e.tasks.memo[q1]));r=e.tasks.memo[q];p=r.args[2]
        self.assertIs(PF.compute(a,m,q,e.tasks.memo),p)
        self.assertEqual(p.args[1].args,(bad,));self.assertEqual(len(p.args[3].args),2)
        self.assertIs(p.args[3].args[0],p.args[3].args[1])
        contrast,=p.args[6].args;self.assertTrue(contrast.args[2].atom)
        self.assertEqual(contrast.args[3].args,())
        self.assertIsNot(e.tasks.memo[q0],e.tasks.memo[q1]);self.assertFalse(p.args[7].args)
        self.assertNotIn(bad,e.tasks.memo);self.assertNotIn(anchor,e.tasks.memo)
        with self.assertRaises(Invalid):e.tasks.value_proof(q)
        with self.assertRaises(Invalid):e.tasks.request(None,q)
        other=C.task(a,Q.const(a,False),C.context(a,(Q.const(a,True),)))
        with self.assertRaises(Invalid):DB.scope_request(a,other,q)
        with self.assertRaises(Invalid):PF.parts(a,m,PF.request(a,anchor,(e.tasks.memo[q0],e.tasks.memo[q0])),e.tasks.memo)
        fake=a.call('evidence/completion-population',*p.args[:6],a.seq(),p.args[7])
        row=a.call('task/result',q,PF.binding(a,q,fake),fake);snap=e.tasks.snapshot()
        forged=a.call('runtime/task-graph',snap.args[0],a.seq(*(row if x.args[0] is q else x for x in snap.args[1].args)),*snap.args[2:])
        with self.assertRaises(Invalid):TaskRuntime.restore(a,m,CFG['frontier_states'],lambda _:None,forged,strategy_config=CFG)

    def test_exact_foreign_prefix_receipt_advances_generic_service(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False))
        data=a.make('pair',(a.atom('key'),a.atom(5)))
        identity=DB.service_definition(a,(typ(a,'object'),),(),inp(a,0),typ(a,'object'))
        datum=DB.service_task(a,anchor,identity,(data,))
        q0=CT.request(a,service(a,anchor,(datum,),(inp(a,0),)))
        bad=service(a,anchor,(anchor,),(inp(a,0),))
        q1=CT.request(a,service(a,anchor,(datum,bad),(inp(a,0),inp(a,1))))
        outer=service(a,anchor,(q0,datum,q1),(inp(a,0),inp(a,1),inp(a,2),a.call('build/completion-population',a.call('build/tuple',a.seq(ref(a,0),ref(a,2)))),a.call('build/resume-completion',ref(a,0))))
        e=start(a,m,outer,CFG)
        # Exposed induced first bound, then real shallower request reopens
        # the same exact data service; no data answer is installed.
        for _ in range(300):
            if datum in e.agenda.groups:break
            e.expand()
        else:self.fail('no first data service request')
        for key in tuple(e.agenda.groups[datum].jobs):e.finish_job(e.agenda.jobs[key],'exposed old data bound')
        self.assertIn(datum,e.tasks.unresolved)
        e=finish(e,'evidence_candidate')
        first=e.tasks.memo[q0];second=e.tasks.memo[q1]
        self.assertIs(first.args[2].args[2],a.symbol('bounded'))
        self.assertIs(second.args[2].args[1].args[0],e.tasks.memo[datum])
        pop=PF.request(a,anchor,(first,second));p=e.tasks.memo[pop].args[2]
        prop,=p.args[7].args
        self.assertEqual(prop.args[:3],(first,datum,e.tasks.memo[datum]))
        self.assertIs(prop.args[3],a.symbol('exact-checked-debt'))
        resumed=CT.resume(a,m,first,e.tasks.memo)
        self.assertIs(CT.checked(a,m,resumed,e.tasks.memo[resumed],e.tasks.memo).args[2],a.symbol('complete'))
        self.assertNotIn(anchor,e.tasks.memo)

    def test_natural_false_population_remains_unresolved(self):
        a,m=arena();x=T.var('x');t=C.task(a,a.term(T.exists(x,T.integers(0,2),x==7)))
        e=start(a,m,t,CFG)
        for _ in range(6000):
            if e.status!='searching':break
            e.expand()
        self.assertEqual(e.status,'unresolved')
        self.assertTrue(events(e,'population_comparison_used'))
        self.assertTrue(events(e,'population_revision_bounded'))
        self.assertFalse(events(e,'population_revision_checked'))
        self.assertIsNone(e.certificate)

    def test_live_two_origins_and_later_checked_route_executor(self):
        # Two explicit exposed witnesses, independently checked membership.
        # Induce fixed bounds on both original body attempts (one true,
        # one false) to isolate the comparison from incumbent search.
        # No proof/program or revised request is supplied.
        a,m=arena();x=T.var('x')
        t=C.task(a,a.term(T.exists(x,T.integers(None,None),x==1)))
        e=start(a,m,t,CFG)
        producer=next(j for j in e.agenda.jobs.values() if j.task is t and j.lane=='primitive')
        for value in (0,1):self.assertTrue(e.try_rule(producer,'exists-intro',(Q.const(a,value),)))
        for key in tuple(e.agenda.groups[t].jobs):
            j=e.agenda.jobs[key]
            if j.kind!='edge':discard(e,j,'exposed isolate two routes')
        original_edges=tuple(j for j in e.agenda.jobs.values() if j.task is t and j.kind=='edge')
        bodies={j.state.args[0].args[2].args[1]:j for j in original_edges}
        bounded=set()
        for _ in range(2000):
            # Bound actual opened body requests at a real worklet boundary.
            for body,owner in bodies.items():
                if body in bounded or owner.key not in e.agenda.jobs or owner.waiting is not body:continue
                self.assertIn(owner.state.args[0].args[2].args[0],e.tasks.memo)
                for key in tuple(e.agenda.groups[body].jobs):
                    job=e.agenda.jobs[key];self.assertNotEqual(job.status,'waiting');e.finish_job(job,'exposed body bound')
                e.fail_scope[body]=(0,10**9);bounded.add(body)
            for key in tuple(e.agenda.groups[t].jobs):
                j=e.agenda.jobs[key]
                if j.kind!='edge' and j.state.op not in ('worklet/population-collect','worklet/population-attempt'):
                    discard(e,j,'exposed isolate population')
            if any(j.waiting is not None and j.waiting.op==PF.KIND for j in e.agenda.jobs.values()):break
            self.assertEqual(e.status,'searching');e.expand()
        else:self.fail('no live comparison of two actual origins')
        self.assertEqual(len(bounded),2)
        self.assertEqual(len(e.feedback_origins),2)
        self.assertNotEqual(e.feedback_origins[0].args[1],e.feedback_origins[1].args[1])
        exact_resume(e,1)
        for _ in range(500):
            if any(j.state.op=='worklet/population-attempt' and j.status=='waiting' for j in e.agenda.jobs.values()):break
            e.expand()
        else:self.fail('no actual competing revision wait')
        exact_resume(e,5000)
        self.assertEqual(e.status,'certificate_candidate')
        self.assertTrue(C.replay(a,m,t,e.certificate))
        self.assertEqual(len(events(e,'population_revision_launched')),2)
        self.assertTrue(events(e,'population_revision_checked'))
        successes=events(e,'population_executor_acquired');self.assertEqual(len(successes),1)
        result=a.unpack(successes[0]['receipt']);definition=a.unpack(successes[0]['definition'])
        o=a.unpack(successes[0]['launch']).args[0]
        self.assertIs(o.args[1].args[1].args[0],Q.const(a,1))
        self.assertIs(result.args[2].args[1].args[0],o.args[3].args[2].args[0])
        launch=a.unpack(successes[0]['launch']);pop=launch.args[1]
        other=next(x for x in pop.args[2].args[7].args if x is not launch.args[2])
        with self.assertRaises(Invalid):PF.revised(a,m,o,pop,other,e.tasks.memo)
        # The learned *structural* executor transfers to a new data task.
        anchor=C.task(a,Q.const(a,False));data=a.make('list',(a.symbol('fresh'),a.atom(9)))
        identity=DB.service_definition(a,(typ(a,'object'),),(),inp(a,0),typ(a,'object'))
        datum=DB.service_task(a,anchor,identity,(data,))
        fresh=CT.request(a,service(a,anchor,(datum,),(inp(a,0),)))
        invoke=DB.service_task(a,anchor,definition,(anchor,fresh))
        z=finish(start(a,m,invoke,CFG),'evidence_candidate')
        self.assertIs(z.tasks.memo[invoke].args[1].args[0],z.tasks.memo[fresh])
        self.assertNotIn(result.args[0],z.tasks.memo)

if __name__=='__main__':unittest.main()
