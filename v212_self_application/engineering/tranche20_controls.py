"""Exposed data-only service/contract controls. These are not discovery problems."""
import collections
import unittest
from tranche2_controls import arena,CONFIG
from tranche3_controls import setup,start,finish
from psolve import dependent_build as DB,scoped_proof as C,proof_rules as Q
from psolve.discovery import Discovery
from psolve.program_kernel import Invalid
from psolve.task_runtime import TaskRuntime

def lit(a,x):return a.call('build/literal',x)
def inp(a,i):return a.call('build/input',a.atom(i))
def ref(a,i):return a.call('build/ref',a.atom(i))
def pr(a,x,i):return a.call('build/project',x,a.atom(i))
def tup(a,*xs):return a.call('build/tuple',a.seq(*xs))
def value(a,i):return pr(a,pr(a,ref(a,i),1),0)
def typ(a,k):return a.call('type/'+k)

def lift_name_service(a):
    # Expected generic structural template; live engine derives the same
    # name from its actual CP13 construction plan, never reads this fixture.
    return DB.service_definition(a,(typ(a,'proof-request'),),(inp(a,0),a.call('build/name',ref(a,0))),
        tup(a,ref(a,0),ref(a,1)),a.call('type/tuple',a.seq(typ(a,'receipt'),typ(a,'name-receipt'))))


def fixture(a):
    member,goal,_,named=setup(a)
    c=C.context(a,(named,));anchor=C.task(a,goal,c);lift=C.task(a,member,c)
    return anchor,lift,C.return_task(a,anchor,lift)

def nested(a,anchor,lift):
    # The outer contract obtains a service definition as a checked data
    # result and uses the returned definition in two later real invocations.
    # The exposed template is structural: proof/name request, not a proof.
    d=lift_name_service(a)
    types,steps,out,ot=d.args
    maker=DB.service_definition(a,(typ(a,'proof-request'),),(inp(a,0),),
        a.call('build/define-service',lit(a,types),lit(a,steps),lit(a,out),lit(a,ot)),typ(a,'service'))
    call=lambda x: a.call('build/invoke',inp(a,0),value(a,0),tup(a,x))
    body=DB.service_definition(a,(typ(a,'proof-request'),typ(a,'proof-request'),typ(a,'service')),
        (a.call('build/invoke',inp(a,0),inp(a,2),tup(a,inp(a,1))),call(inp(a,1)),call(inp(a,0))),
        a.call('build/record',a.symbol('object/returned-services'),a.seq(value(a,0),ref(a,1),ref(a,2))),
        a.call('type/tagged',a.symbol('object/returned-services'),a.seq(typ(a,'service'),typ(a,'receipt'),typ(a,'receipt'))))
    return DB.service_task(a,anchor,body,(anchor,lift,maker)),d

class TypedServices(unittest.TestCase):
    def test_actual_return_path_invokes_typed_structural_service(self):
        a,m=arena();anchor,lift,ret=fixture(a);e=finish(start(a,m,ret))
        self.assertTrue(C.replay(a,m,ret,e.certificate))
        q=DB.service_task(a,anchor,lift_name_service(a),(lift,))
        r=e.tasks.memo[q];x,y=r.args[1].args[0].args
        self.assertEqual(r.args[1].op,'result/checked-service')
        self.assertIs(x,e.tasks.memo[lift]);self.assertIs(y,e.tasks.memo[y.args[0]])
        self.assertTrue(any(z['status']=='structural_service_checked' and z['task']==a.pack(q) for z in e.events))
        second=C.return_request(a,ret,x)
        self.assertIn(second,e.tasks.memo)
        with self.assertRaises(Invalid):e.tasks.value_proof(q)
        with self.assertRaises(Invalid):C.replay(a,m,ret,r.args[2])

    def test_dynamic_definition_output_then_two_invocations(self):
        a,m=arena();anchor,lift,_=fixture(a);q,d=nested(a,anchor,lift)
        e=finish(start(a,m,q),'evidence_candidate')
        result=e.tasks.memo[q];out=result.args[1].args[0]
        self.assertEqual(out.op,'object/returned-services')
        self.assertIs(out.args[0],d)
        calls=tuple(x for x in e.tasks.memo if x.op=='task/service' and x.args[1] is d)
        self.assertEqual(set(calls),{DB.service_task(a,anchor,d,(lift,)),DB.service_task(a,anchor,d,(anchor,))})
        self.assertIs(out.args[1],e.tasks.memo[DB.service_task(a,anchor,d,(lift,))])
        self.assertIs(out.args[2],e.tasks.memo[DB.service_task(a,anchor,d,(anchor,))])
        self.assertEqual(len([z for z in e.events if z['status']=='structural_service_checked']),4)
        for call in calls:
            r=e.tasks.memo[call];self.assertIs(DB.binding(a,m,call,r.args[2],e.tasks.memo),r.args[1])
        self.assertFalse(e.tasks.active);self.assertFalse(e.learn.entries);self.assertFalse(e.growth.defs)

    def test_dynamic_return_requires_exact_lift_and_name_receipts(self):
        a,m=arena();anchor,lift,ret=fixture(a)
        d=DB.service_definition(a,(typ(a,'object'),typ(a,'proof-request')),
            (inp(a,1),a.call('build/name',ref(a,0)),a.call('build/checked-return',inp(a,0),ref(a,0),ref(a,1))),
            tup(a,ref(a,0),ref(a,1),ref(a,2)),a.call('type/tuple',a.seq(typ(a,'receipt'),typ(a,'name-receipt'),typ(a,'receipt'))))
        q=DB.service_task(a,anchor,d,(ret,lift));e=finish(start(a,m,q),'evidence_candidate')
        first,name,second=e.tasks.memo[q].args[1].args[0].args
        self.assertIs(second.args[0],C.return_request(a,ret,first))
        self.assertTrue(C.replay(a,m,second.args[0],second.args[2]))
        self.assertIs(DB.next_request(a,m,q,(first,name),e.tasks.memo),second.args[0])
        with self.assertRaises(Invalid):DB.next_request(a,m,q,(first,second),e.tasks.memo)
        with self.assertRaises(Invalid):DB.next_request(a,m,q,(first,name),{k:v for k,v in e.tasks.memo.items() if k is not first.args[0]})

    def test_structural_output_does_not_certify_false_anchor(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False));truth=C.task(a,Q.const(a,True))
        q=DB.service_task(a,anchor,lift_name_service(a),(truth,));e=finish(start(a,m,q),'evidence_candidate')
        self.assertNotIn(anchor,e.tasks.memo)
        with self.assertRaises(Invalid):C.replay(a,m,anchor,e.certificate)
        with self.assertRaises(Invalid):e.tasks.value_proof(q)

    def test_bad_inputs_templates_hosts_and_reserved_records_rejected(self):
        a,m=arena();anchor,lift,_=fixture(a);d=lift_name_service(a)
        for args in ((),(a.atom(2),),(lift,lift)):
            with self.assertRaises(Invalid):DB.parts(a,DB.service_task(a,anchor,d,args))
        for expr in (inp(a,1),ref(a,0),a.call('build/evaluate',inp(a,0)),a.call('goal/host',a.symbol('finite-domain-evaluation')),a.call('build/record',a.symbol('proof/step'),a.seq(inp(a,0)))):
            bad=DB.service_definition(a,(typ(a,'proof-request'),),(expr,),ref(a,0),typ(a,'receipt'))
            with self.assertRaises(Invalid):DB.parts(a,DB.service_task(a,anchor,bad,(lift,)))
        # A typed service cannot request an arbitrary native/meta operation.
        bad=DB.service_definition(a,(typ(a,'object'),),(inp(a,0),),ref(a,0),typ(a,'receipt'))
        q=DB.service_task(a,anchor,bad,(a.call('task/policy'),))
        with self.assertRaises(Invalid):DB.next_request(a,m,q,(),{})

    def test_foreign_scope_cannot_be_opened_or_promoted(self):
        a,m=arena();anchor,lift,_=fixture(a)
        foreign=C.task(a,lift.args[0],C.empty(a))
        q=DB.service_task(a,anchor,lift_name_service(a),(foreign,))
        e=finish(start(a,m,q),'unresolved')
        self.assertNotIn(foreign,e.tasks.memo)
        self.assertFalse(any(z['status']=='task_opened' and z['task']==a.pack(foreign) for z in e.events))
        self.assertNotIn(q,e.tasks.memo)

    def test_wrong_output_type_and_forged_receipt_fail_bounded(self):
        a,m=arena();anchor,lift,_=fixture(a)
        for out,ot in ((ref(a,0),typ(a,'symbol')),(lit(a,a.call('task/result',lift,a.atom(True),a.atom(True))),typ(a,'receipt'))):
            d=DB.service_definition(a,(typ(a,'proof-request'),),(inp(a,0),),out,ot)
            q=DB.service_task(a,anchor,d,(lift,));e=finish(start(a,m,q),'unresolved')
            self.assertNotIn(q,e.tasks.memo);self.assertIn(lift,e.tasks.memo)
            self.assertIsNone(e.certificate)

    def test_restore_checks_actual_nested_wait_and_exact_registers(self):
        a,m=arena();anchor,lift,_=fixture(a);q,d=nested(a,anchor,lift)
        e=start(a,m,q)
        for _ in range(1000):
            if any(j.task.op=='task/service' and j.task.args[1] is d and j.waiting is not None for j in e.agenda.jobs.values()):break
            e.expand()
        else:self.fail('no nested service wait')
        a.m=None;wire=e.snapshot();taskwire=a.pack(q);a.m=m
        paid=m.paid;counts=dict(m.count);begin=len(e.events)
        finish(e,'evidence_candidate');a.m=None;final=e.snapshot();a.m=m
        b,n=arena();b.m=None;other=Discovery.restore(b,n,b.unpack(taskwire),CONFIG,wire)
        n.paid=paid;n.count=collections.Counter(counts);b.m=n
        finish(other,'evidence_candidate');b.m=None
        self.assertEqual(other.snapshot(),final);self.assertEqual(n.paid,m.paid);self.assertEqual(n.count,m.count)
        self.assertEqual(other.events,e.events[begin:])

    def test_pure_structural_construction_and_typed_proof_request(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False))
        # A null-dependency data constructor is not a solver or proof.
        d=DB.service_definition(a,(typ(a,'object'),),(),
            a.call('build/record',a.symbol('object/boxed'),a.seq(inp(a,0))),
            a.call('type/tagged',a.symbol('object/boxed'),a.seq(typ(a,'object'))))
        box=DB.service_task(a,anchor,d,(Q.const(a,True),))
        # A second service obtains that typed result and turns its exact
        # returned syntax into a proof request; the checker must solve it.
        outer=DB.service_definition(a,(typ(a,'object'),typ(a,'proof-request')),
            (inp(a,0),a.call('build/proof-request',pr(a,value(a,0),0),inp(a,1))),
            ref(a,1),typ(a,'receipt'))
        q=DB.service_task(a,anchor,outer,(box,anchor));e=finish(start(a,m,q),'evidence_candidate')
        br=e.tasks.memo[box]
        self.assertEqual(br.args[2].args[1].args,())
        truth=C.task(a,Q.const(a,True))
        self.assertIs(e.tasks.memo[q].args[1].args[0],e.tasks.memo[truth])
        self.assertNotIn(anchor,e.tasks.memo)

    def test_abstract_actual_checked_plan_then_reapply_to_new_input(self):
        a,m=arena();anchor,lift,_=fixture(a)
        def plan(t):
            return a.call('task/build',anchor,a.seq(lit(a,t),a.call('build/name',ref(a,0))),tup(a,ref(a,0),ref(a,1)))
        p=plan(lift);source=finish(start(a,m,p),'evidence_candidate')
        ot=a.call('type/tuple',a.seq(typ(a,'receipt'),typ(a,'name-receipt')))
        q=DB.abstract_checked_plan(a,m,p,source.tasks.memo[p],source.tasks.memo,ot)
        q2=DB.service_task(a,anchor,q.args[1],(anchor,))
        self.assertIs(q2,DB.abstract_plan(a,plan(anchor),ot))
        self.assertIs(q.args[2].args[0],lift);self.assertIs(q2.args[2].args[0],anchor)
        self.assertNotIn(q2,source.tasks.memo)
        # New root has no old checked memo or proof inserted.
        fresh=start(a,m,q2);self.assertFalse(fresh.tasks.memo)
        finish(fresh,'evidence_candidate')
        self.assertIs(fresh.tasks.memo[q2].args[1].args[0].args[0],fresh.tasks.memo[anchor])
        with self.assertRaises(Invalid):DB.abstract_checked_plan(a,m,p,source.tasks.memo[p],{},ot)

    def test_same_name_self_request_is_rejected_by_common_cycle_guard(self):
        a,m=arena();anchor=C.task(a,Q.const(a,True))
        d=DB.service_definition(a,(typ(a,'proof-request'),typ(a,'service')),
            (a.call('build/invoke',inp(a,0),inp(a,1),tup(a,inp(a,0),inp(a,1))),),
            ref(a,0),typ(a,'receipt'))
        q=DB.service_task(a,anchor,d,(anchor,d))
        e=finish(start(a,m,q),'unresolved')
        self.assertTrue(any(z['status']=='cyclic_task_rejected' for z in e.events))
        self.assertNotIn(q,e.tasks.memo);self.assertFalse(e.tasks.active)

    def test_bad_nested_service_is_a_local_bounded_failure(self):
        a,m=arena();anchor=C.task(a,Q.const(a,True))
        d=lift_name_service(a)
        parent=DB.service_definition(a,(typ(a,'service'),typ(a,'proof-request')),
            (a.call('build/invoke',inp(a,1),inp(a,0),tup(a,lit(a,a.atom(7)))),),
            ref(a,0),typ(a,'receipt'))
        q=DB.service_task(a,anchor,parent,(d,anchor))
        e=finish(start(a,m,q),'unresolved')
        self.assertFalse(e.tasks.active);self.assertNotIn(q,e.tasks.memo)
        self.assertFalse(any(t.op=='task/service' and t is not q for t in e.tasks.unresolved))

    def test_service_result_wire_rejects_tampered_value(self):
        a,m=arena();anchor,lift,_=fixture(a);q=DB.service_task(a,anchor,lift_name_service(a),(lift,))
        e=finish(start(a,m,q),'evidence_candidate');r=e.tasks.memo[q]
        bad=a.call('task/result',q,a.call('result/checked-service',a.atom(True)),r.args[2])
        active,memo,*tail=e.tasks.snapshot().args
        s=a.call('runtime/task-graph',active,a.seq(*(bad if x is r else x for x in memo.args)),*tail)
        with self.assertRaises(Invalid):TaskRuntime.restore(a,m,CONFIG['frontier_states'],lambda _:None,s)
