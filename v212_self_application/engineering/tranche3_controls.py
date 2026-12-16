"""Exposed structural wiring controls only; never discovery benchmarks."""
import collections
import unittest
from tranche2_controls import arena, CONFIG
from psolve import scoped_proof as C, terms as T, proof_rules as Q, discovery as D, base_engine as B, base_objects as O
from psolve.task_runtime import TaskRuntime
from psolve.program_kernel import Invalid


def setup(a):
    x,w,S,R,Z=map(T.var,('x','w','S','R','Z'))
    member=a.term(T.member(w,S))
    goal=a.term(T.member(w,R))
    universal=a.term(T.forall(x,S,T.member(x,R)))
    named=a.term(T.named('given',T.And(T.member(w,S),T.forall(x,S,T.member(x,R)))))
    return member,goal,universal,named


def start(a,m,t):
    e=D.Discovery(a,m,t,CONFIG);e.initialize();return e


def finish(e,expected='certificate_candidate'):
    for _ in range(1000):
        if e.status!='searching':break
        e.expand()
    if e.status!=expected:raise AssertionError(e.stats())
    return e


class ScopeControls(unittest.TestCase):
    def test_live_scoped_projection_unname_instantiation(self):
        a,m=arena();member,goal,universal,named=setup(a)
        c=C.context(a,(named,));t=C.task(a,goal,c)
        e=finish(start(a,m,t))
        self.assertTrue(C.replay(a,m,t,e.certificate))
        self.assertIs(e.tasks.memo[t].args[1],a.call('result/conditional-proof',goal,c))
        self.assertIn(C.task(a,member,c),e.tasks.memo)
        self.assertIn(C.task(a,universal,c),e.tasks.memo)
        rules={edge.args[1].atom for edge in e.frontier.edges if edge.op=='evidence/inference-scoped'}
        self.assertTrue(set(C.CONTEXT_RULES)<=rules)
        self.assertEqual(len(e.learn.entries),0);self.assertEqual(len(e.growth.defs),0)
        self.assertFalse(e.equivalence.edges)
        self.assertNotIn(C.task(a,goal),e.tasks.memo)
        with self.assertRaises(Invalid):Q.replay(a,m,goal,e.certificate)

    def test_absent_membership_never_enumerated(self):
        a,m=arena();member,goal,universal,_=setup(a)
        t=C.task(a,goal,C.context(a,(universal,)))
        e=finish(start(a,m,t),'unresolved')
        self.assertNotIn(t,e.tasks.memo)
        self.assertEqual(len(e.contexts[t.args[1]].facts),1)
        self.assertNotIn(member,e.contexts[t.args[1]].facts)

    def test_foreign_scope_and_assumption_index_rejected(self):
        a,m=arena();member,goal,universal,named=setup(a)
        t=C.task(a,goal,C.context(a,(named,)))
        e=finish(start(a,m,t))
        wrong=C.task(a,goal,C.context(a,(universal,)))
        self.assertIsNot(t,wrong)
        with self.assertRaises(Invalid):C.replay(a,m,wrong,e.certificate)
        with self.assertRaises(Invalid):C.replay(a,m,C.task(a,goal),e.certificate)
        p=C.proof(a,wrong,'context-assumption',(a.atom(0),),())
        with self.assertRaises(Invalid):C.replay(a,m,wrong,p)
        # A scoped proof may not be recorded as unscoped True.
        r=TaskRuntime(a,m,100,lambda _:None);r.request(None,wrong)
        with self.assertRaises(Invalid):r.complete_proof(wrong,e.certificate)

    def test_instantiation_certificate_requires_checked_membership(self):
        a,m=arena();member,goal,universal,_=setup(a)
        c=C.context(a,(universal,));t=C.task(a,goal,c)
        up=C.proof(a,C.task(a,universal,c),'context-assumption',(a.atom(0),),())
        omitted=C.proof(a,t,'context-instantiate',(universal,member.args[0]),(up,))
        with self.assertRaises(Invalid):C.replay(a,m,t,omitted)
        forged=C.proof(a,C.task(a,member,c),'context-assumption',(a.atom(0),),())
        with self.assertRaises(Invalid):C.replay(a,m,t,C.proof(a,t,'context-instantiate',(universal,member.args[0]),(up,forged)))

    def test_checked_dependent_return_live_order(self):
        a,m=arena();member,goal,universal,named=setup(a)
        c=C.context(a,(named,));original=C.task(a,goal,c);lift=C.task(a,member,c)
        t=C.return_task(a,original,lift);e=finish(start(a,m,t))
        second=C.task(a,goal,C.extend(a,c,member))
        self.assertTrue(C.replay(a,m,t,e.certificate))
        self.assertIs(e.tasks.memo[t].args[1],a.call('result/checked-return',original))
        self.assertIs(e.certificate.args[3].args[0],e.tasks.memo[lift].args[2])
        self.assertIs(e.certificate.args[3].args[1],e.tasks.memo[second].args[2])
        records=e.events
        i=next(i for i,r in enumerate(records) if r['status']=='task_checked_result' and r['task']==a.pack(lift))
        j=next(i for i,r in enumerate(records) if r['status']=='dependent_return_generated')
        k=next(i for i,r in enumerate(records) if r['status']=='task_opened' and r['task']==a.pack(second))
        self.assertLess(i,j);self.assertLess(j,k)
        self.assertEqual(records[j]['lift_result'],a.pack(e.tasks.memo[lift]))
        self.assertEqual(records[j]['return_task'],a.pack(second))
        self.assertEqual(len(e.learn.entries),0);self.assertEqual(len(e.growth.defs),0)

    def test_closed_dependent_return_is_replayed_as_original_goal(self):
        a,m=arena();truth=Q.const(a,True)
        original=C.task(a,a.term(T.And(True,True)));lift=C.task(a,truth)
        t=B.req(a,'subtask',C.return_task(a,original,lift))
        e=finish(start(a,m,t))
        self.assertTrue(C.replay(a,m,t.args[0],e.certificate))
        self.assertTrue(C.replay(a,m,original,e.certificate))
        self.assertIs(e.tasks.memo[t].args[1],C.result_value(a,t.args[0]))
        self.assertEqual(e.tasks.active,[])

    def test_failed_lift_never_generates_second_request(self):
        a,m=arena();t=C.return_task(a,C.task(a,Q.const(a,True)),C.task(a,Q.const(a,False)))
        e=finish(start(a,m,t),'unresolved')
        self.assertNotIn(t,e.tasks.memo)
        self.assertFalse(any(x['status']=='dependent_return_generated' for x in e.events))
        self.assertEqual(len(e.contexts),0)

    def test_failed_return_not_settled_despite_checked_lift(self):
        a,m=arena();lift=C.task(a,Q.const(a,True));t=C.return_task(a,C.task(a,Q.const(a,False)),lift)
        e=finish(start(a,m,t),'unresolved')
        self.assertIn(lift,e.tasks.memo);self.assertNotIn(t,e.tasks.memo)
        self.assertTrue(any(x['status']=='dependent_return_generated' for x in e.events))

    def test_return_scope_and_foreign_binding_rejection(self):
        a,m=arena();member,goal,universal,named=setup(a)
        c=C.context(a,(named,));lift=C.task(a,member,c);orig=C.task(a,goal,c)
        with self.assertRaises(Invalid):C.return_task(a,orig,C.task(a,member))
        with self.assertRaises(Invalid):C.return_task(a,orig,orig)
        t=C.return_task(a,orig,lift);e=finish(start(a,m,t))
        with self.assertRaises(Invalid):C.return_request(a,t,e.tasks.memo[t])
        unrelated=C.return_task(a,orig,C.task(a,universal,c))
        with self.assertRaises(Invalid):C.replay(a,m,unrelated,e.certificate)

    def test_scoped_return_checkpoint_mid_dependency(self):
        a,m=arena();member,goal,universal,named=setup(a)
        c=C.context(a,(named,));original=C.task(a,goal,c);lift=C.task(a,member,c)
        t=C.return_task(a,original,lift);e=start(a,m,t)
        second=C.task(a,goal,C.extend(a,c,member))
        for _ in range(1000):
            if second in e.tasks.parents:break
            e.expand()
        self.assertIn(second,e.tasks.parents);self.assertIn(lift,e.tasks.memo)
        a.m=None;wire=e.snapshot();taskwire=a.pack(t);a.m=m
        paid=m.paid;counts=dict(m.count);event_start=len(e.events)
        finish(e);a.m=None;final=e.snapshot();a.m=m
        b,n=arena();b.m=None;other=D.Discovery.restore(b,n,b.unpack(taskwire),CONFIG,wire)
        n.paid=paid;n.count=collections.Counter(counts);b.m=n
        finish(other);b.m=None
        self.assertEqual(other.snapshot(),final)
        self.assertEqual(n.paid,m.paid);self.assertEqual(n.count,m.count)
        self.assertEqual(other.events,e.events[event_start:])

    def test_scope_separated_observed_graph(self):
        a,m=arena();_,goal,_,named=setup(a);c=C.context(a,(named,))
        e=finish(start(a,m,C.task(a,goal,c)))
        self.assertTrue(any(x.op=='evidence/inference-scoped' for x in e.frontier.edges))
        observed=e.frontier.avoid(goal,a.seq())
        self.assertEqual(observed.args[3].atom,'observed-graph-no-route')


if __name__=='__main__':unittest.main(verbosity=2)
