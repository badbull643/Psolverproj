"""Exposed structural recovery tests. No discovery tasks or math library."""
import unittest
from tranche2_controls import arena
from tranche3_controls import start,finish,setup
from psolve import dependent_build as DB, scoped_proof as C, proof_rules as Q, base_engine as B
from psolve.task_runtime import TaskRuntime
from psolve.program_kernel import Invalid

class ConstructionControls(unittest.TestCase):
    def fixture(self):
        a,m=arena();member,goal,_,named=setup(a)
        c=C.context(a,(named,));l=C.task(a,member,c)
        return a,m,C.return_task(a,C.task(a,goal,c),l)

    def test_live_recursive_checked_named_result_drives_return(self):
        a,m,t=self.fixture();e=finish(start(a,m,t))
        plan=DB.return_plan(a,t);inner=plan.args[1].args[0].args[0]
        self.assertIn(inner,e.tasks.memo);self.assertIn(plan,e.tasks.memo)
        ir=e.tasks.memo[inner];first,named=ir.args[1].args[0].args
        self.assertIs(first,e.tasks.memo[t.args[1]])
        name=named.args[0];self.assertEqual(name.op,'task/name')
        self.assertIs(e.tasks.memo[name],named)
        self.assertIs(named.args[2],a.call('proof/task-dependency',first))
        second=C.return_request(a,t,first)
        self.assertIs(DB.next_request(a,m,plan,(ir,),e.tasks.memo),second)
        events=e.events
        ni=next(i for i,r in enumerate(events) if r['status']=='task_checked_result' and r['task']==a.pack(name))
        qi=next(i for i,r in enumerate(events) if r['status']=='dependent_return_generated')
        oi=next(i for i,r in enumerate(events) if r['status']=='task_opened' and r['task']==a.pack(second))
        self.assertLess(ni,qi);self.assertLess(qi,oi)
        self.assertTrue(C.replay(a,m,t,e.certificate))
        self.assertFalse(e.tasks.active)

    def test_foreign_register_and_tampered_evidence_rejected(self):
        a,m,t=self.fixture();e=finish(start(a,m,t));plan=DB.return_plan(a,t)
        r=e.tasks.memo[plan];inner=r.args[2].args[1].args[0]
        with self.assertRaises(Invalid):DB.next_request(a,m,plan,(e.tasks.memo[t.args[1]],),e.tasks.memo)
        with self.assertRaises(Invalid):DB.binding(a,m,plan,a.call('evidence/checked-construction',plan,r.args[2].args[1],a.atom(True)),e.tasks.memo)
        with self.assertRaises(Invalid):DB.next_request(a,m,plan,(inner,),{k:v for k,v in e.tasks.memo.items() if k is not inner.args[0]})
        with self.assertRaises(Invalid):e.tasks.value_proof(plan)
        # The recursive record is not a proof certificate.
        with self.assertRaises(Invalid):C.replay(a,m,t,r.args[2])

    def test_forward_register_unsupported_expression_and_wrapped_meta_rejected(self):
        a,m,t=self.fixture();anchor=t.args[0];lit=lambda v:a.call('build/literal',v)
        for bad in (a.call('build/ref',a.atom(0)),a.call('build/evaluate',lit(anchor))):
            with self.assertRaises(Invalid):DB.parts(a,a.call('task/build',anchor,a.seq(bad),lit(anchor)))
        bad=a.call('task/subtask',a.call('task/policy'))
        q=a.call('task/build',anchor,a.seq(lit(bad)),lit(anchor))
        with self.assertRaises(Invalid):DB.next_request(a,m,q,(),{})

    def test_failed_lift_does_not_construct_second_or_names(self):
        a,m=arena();t=C.return_task(a,C.task(a,Q.const(a,True)),C.task(a,Q.const(a,False)))
        e=finish(start(a,m,t),'unresolved')
        self.assertFalse(any(q.op in ('task/name','task/build') for q in e.tasks.memo))
        self.assertFalse(any(r['status']=='dependent_return_generated' for r in e.events))
        self.assertFalse(e.tasks.active)

    def test_orphan_wrapper_releases_child_without_negative_memo(self):
        a,m=arena();root=C.task(a,Q.const(a,True));child=C.task(a,Q.const(a,False))
        e=start(a,m,root);wrapper=B.req(a,'subtask',child)
        j=next(iter(e.agenda.jobs.values()))
        # A genuine independently open wrapper owns its child.
        k,leaf=e.tasks.request(root,wrapper,owner=j.key)
        self.assertEqual(k,'open');self.assertIs(leaf,child)
        e.open_group(leaf,2,j.priority)
        self.assertIs(e.tasks.detach(j.key),wrapper)
        e._orphan(wrapper)
        for q in (wrapper,child):
            self.assertNotIn(q,e.tasks.active);self.assertNotIn(q,e.tasks.unresolved)
        self.assertIn(root,e.tasks.active)

    def test_prospective_wrapper_cannot_link_back_to_active_parent(self):
        a,m=arena();root=C.task(a,Q.const(a,True))
        e=start(a,m,root);j=next(iter(e.agenda.jobs.values()))
        wrapper=B.req(a,'subtask',B.req(a,'subtask',root))
        self.assertEqual(e.tasks.request(root,wrapper,owner=j.key),('cycle',None))
        self.assertNotIn(wrapper,e.tasks.active)
        self.assertNotIn(j.key,e.tasks.links)

    def test_resume_while_nested_build_waits_for_checked_lift(self):
        import collections
        a,m,t=self.fixture();e=start(a,m,t);lift=t.args[1]
        for _ in range(500):
            if lift in e.tasks.parents:break
            e.expand()
        else:self.fail('no nested pending lift')
        self.assertTrue(any(q.op=='task/build' for q in e.tasks.active))
        a.m=None;wire=e.snapshot();taskwire=a.pack(t);a.m=m
        paid=m.paid;counts=dict(m.count);begin=len(e.events)
        finish(e);a.m=None;final=e.snapshot();a.m=m
        b,n=arena();b.m=None
        from psolve.discovery import Discovery
        from tranche2_controls import CONFIG
        other=Discovery.restore(b,n,b.unpack(taskwire),CONFIG,wire)
        n.paid=paid;n.count=collections.Counter(counts);b.m=n
        finish(other);b.m=None
        self.assertEqual(other.snapshot(),final)
        self.assertEqual(n.paid,m.paid);self.assertEqual(n.count,m.count)
        self.assertEqual(other.events,e.events[begin:])
