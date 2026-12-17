"""Exposed structural CP42 controls, not independent mathematical discovery."""
import unittest,collections
from tranche40_controls import CFG,build_fixture
from tranche2_controls import arena
from tranche3_controls import finish
from tranche6_controls import exact_resume
from psolve import base_objects as O,dependent_build as DB,completion_tasks as CT,scoped_proof as C,proof_rules as Q,support_tasks as S,construction as GC
from psolve.discovery import Discovery
from psolve.task_runtime import TaskRuntime
from psolve.program_kernel import Invalid

CONFIG=dict(CFG,unified_completion=True,completion_proof_routes=True,
            structural_handoffs=False,frontier_states=1200,proof_steps=48)

def typ(a,k):return a.call('type/'+k)
def inp(a,i):return a.call('build/input',a.atom(i))
def lit(a,v):return a.call('build/literal',v)
def ref(a,i):return a.call('build/ref',a.atom(i))
def vec(a,*xs):return a.call('build/tuple',a.seq(*xs))
def service(a,anchor,args,steps):
    n=len(steps)
    d=DB.service_definition(a,(typ(a,'task-request'),)*len(args),steps,vec(a,*(ref(a,i) for i in range(n))),a.call('type/tuple',a.seq(*(typ(a,'receipt') for _ in steps))))
    return DB.service_task(a,anchor,d,args)
def start(a,m,q,config=CONFIG):
    e=Discovery(a,m,q,config);e.initialize();return e
def events(e,status):return [x for x in e.events if x['status']==status]

class CompletionControls(unittest.TestCase):
    def test_recursive_heterogeneous_completion_and_exact_resume(self):
        a,m=arena();nested,_,generic,data,anchor,_=build_fixture(a)
        true=C.task(a,Q.const(a,True))
        graph=a.call('evidence/observed-graph',a.seq(a.call('evidence/inference',true.args[0],a.symbol('truth'),a.seq(),a.seq())),a.atom(0))
        support=S.request(a,true,graph,())
        # Root completion owns an actual support-analysis subtask, a
        # nested heterogeneous completion, a checked name and a proof.
        q0_plan=service(a,anchor,(generic,true),(inp(a,0),inp(a,1)))
        q0=CT.request(a,q0_plan)
        q=CT.request(a,service(a,anchor,(support,q0_plan,true),(inp(a,0),a.call('build/complete',inp(a,1),lit(a,a.seq())),a.call('build/name',ref(a,0)),inp(a,2))))
        e=start(a,m,q)
        for _ in range(250):
            if any(j.task is q0 and j.status=='waiting' for j in e.agenda.jobs.values()):break
            e.expand()
        else:self.fail('no actual nested completion wait')
        exact_resume(e,1000);self.assertEqual(e.status,'evidence_candidate')
        p=CT.checked(a,m,q,e.tasks.memo[q],e.tasks.memo)
        self.assertIs(p.args[2],a.symbol('complete'))
        self.assertIs(p.args[1].args[0],e.tasks.memo[support])
        self.assertIs(p.args[1].args[1],e.tasks.memo[q0])
        self.assertEqual(p.args[1].args[2].args[0].op,'task/name')
        self.assertIs(p.args[1].args[3],e.tasks.memo[true])
        self.assertNotIn(anchor,e.tasks.memo)
        self.assertIs(e.tasks.memo[generic].args[1].args[0],data)
        self.assertIs(p.args[3],e.tasks.memo[q.args[1]])
        with self.assertRaises(Invalid):e.tasks.value_proof(q)
    def test_live_bounded_progress_is_not_proof(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False))
        good=C.task(a,Q.const(a,True));bad=anchor
        q=CT.request(a,service(a,anchor,(good,bad),(inp(a,0),inp(a,1))))
        e=finish(start(a,m,q),'evidence_candidate');r=e.tasks.memo[q];p=CT.checked(a,m,q,r,e.tasks.memo)
        self.assertIs(p.args[2],a.symbol('bounded'));self.assertEqual(p.args[1].args,(e.tasks.memo[good],))
        self.assertIs(p.args[3].args[0],bad);self.assertIs(p.args[3].args[1],e.tasks.unresolved[bad])
        self.assertNotIn(bad,e.tasks.memo);self.assertNotIn(q.args[1],e.tasks.memo)
        with self.assertRaises(Invalid):CT.resume(a,m,r,e.tasks.memo)
        with self.assertRaises(Invalid):e.tasks.value_proof(q)
        counterfeit=a.call('evidence/task-completion',q,a.seq(),*p.args[2:])
        with self.assertRaises(Invalid):CT.binding(a,m,q,counterfeit,e.tasks.memo)
        # Restore exact historical observation without converting it into proof.
        a.m=None
        try:wire=e.snapshot();task=a.pack(q)
        finally:a.m=m
        b,n=arena();b.m=None;z=Discovery.restore(b,n,b.unpack(task),CONFIG,wire)
        self.assertEqual(z.snapshot(),wire)
    def test_new_actual_checked_debt_resumes_exact_prefix(self):
        a,m=arena();rt=TaskRuntime(a,m,400,lambda _:None,strategy_config=CONFIG)
        anchor=C.task(a,Q.const(a,False));good=C.task(a,Q.const(a,True))
        # Explicit control: an independent bounded attempt at a true goal is
        # later checked by the real kernel. This is not mathematical search.
        data=a.make('record',(a.make('pair',(a.atom('field'),a.atom(9))),))
        identity=DB.service_definition(a,(typ(a,'object'),),(),inp(a,0),typ(a,'object'))
        datum=DB.service_task(a,anchor,identity,(data,))
        plan=service(a,anchor,(datum,good),(inp(a,0),inp(a,1)))
        q=CT.request(a,plan)
        rt.request(None,q);rt.request(q,datum,a.call('worklet/id',a.atom(0)))
        rd=rt.complete_build(datum,());rt.detach(a.call('worklet/id',a.atom(0)))
        rt.request(q,good,a.call('worklet/id',a.atom(1)));rt.abandon_proof(good,'control bounded attempt');rt.detach(a.call('worklet/id',a.atom(1)))
        partial=rt.complete_progress(q,(rd,),debt=good,reason=rt.unresolved[good]);rt.drain_completed()
        with self.assertRaises(Invalid):CT.resume(a,m,partial,rt.memo)
        rt.reopen(good);rt.request(None,good);rg=rt.complete_proof(good,C.proof(a,good,'truth',(),()));rt.drain_completed()
        q2=CT.resume(a,m,partial,rt.memo);self.assertEqual(q2.args[2].args,(rd,rg))
        rt.request(None,q2);rt.request(q2,plan,a.call('worklet/id',a.atom(2)));full=rt.complete_build(plan,(rd,rg));rt.detach(a.call('worklet/id',a.atom(2)))
        result=rt.complete_progress(q2,(rd,rg),record=full);rt.drain_completed()
        self.assertIs(CT.checked(a,m,q2,result,rt.memo).args[3],full)
        self.assertIs(CT.checked(a,m,q,partial,rt.memo).args[2],a.symbol('bounded'))
        with self.assertRaises(Invalid):CT.certificate(a,m,q,(rd,),rt.memo,debt=good,reason=a.atom('fake'),unresolved=rt.unresolved)
        snap=rt.snapshot();self.assertIs(TaskRuntime.restore(a,m,400,lambda _:None,snap,strategy_config=CONFIG).snapshot(),snap)
    def test_grammar_discovers_executor_for_completion_request(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False));true=C.task(a,Q.const(a,True))
        completion=CT.request(a,service(a,anchor,(true,),(inp(a,0),)))
        # The desired checked-return type is a contract, not the output.
        # The grammar must synthesize and execute the request through the
        # ordinary dependent service runtime rather than use an answer.
        pattern=a.call('synth/type',a.call('type/result-of',completion,typ(a,'object')))
        task=GC.request(a,anchor,(typ(a,'task-request'),),(completion,),pattern)
        e=finish(start(a,m,task),'evidence_candidate')
        r=e.tasks.memo[task];d,service_receipt=O.need(r.args[1],'result/synthesis',2)
        self.assertIs(service_receipt.args[1].args[0],e.tasks.memo[completion])
        self.assertIn(completion,e.tasks.memo);self.assertNotIn(anchor,e.tasks.memo)
        self.assertTrue(events(e,'task_completion_checked'))
        # Transfer the generated service, not its first receipt, to a new
        # completion in a fresh runtime with no inherited checked memo.
        data=a.make('record',(a.make('pair',(a.atom('other'),a.atom(17))),))
        identity=DB.service_definition(a,(typ(a,'object'),),(),inp(a,0),typ(a,'object'))
        datum=DB.service_task(a,anchor,identity,(data,))
        q2=CT.request(a,service(a,anchor,(datum,),(inp(a,0),)))
        invoke=DB.service_task(a,anchor,d,(anchor,q2))
        fresh=finish(start(a,m,invoke),'evidence_candidate')
        self.assertIs(fresh.tasks.memo[invoke].args[1].args[0],fresh.tasks.memo[q2])
        self.assertIs(fresh.tasks.memo[datum].args[1].args[0],data)
        self.assertNotIn(completion,fresh.tasks.memo)
        self.assertNotIn(anchor,fresh.tasks.memo)
    def test_actual_scoped_proof_consumes_complete_vector(self):
        a,m=arena();h=Q.const(a,True);t=C.task(a,a.call('term/and',h,h))
        e=finish(start(a,m,t))
        self.assertTrue(C.replay(a,m,t,e.certificate))
        self.assertTrue(events(e,'completion_proof_route_used'))
        self.assertTrue(any(q.op==CT.KIND for q in e.tasks.memo))
        # CP42 progress cannot replace proof authority.
        for q,r in e.tasks.memo.items():
            if q.op==CT.KIND:
                self.assertIs(r.args[2].args[2],a.symbol('complete'))
                with self.assertRaises(Invalid):e.tasks.value_proof(q)
if __name__=='__main__':unittest.main()
