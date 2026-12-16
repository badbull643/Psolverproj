"""Exposed structural controls, not primary mathematics discovery."""
import collections
import unittest
from tranche2_controls import arena,CONFIG
from tranche3_controls import setup,start,finish
from psolve import scoped_proof as C, support_tasks as S, proof_rules as Q, terms as T, discovery as D
from psolve.proof_frontier import ProofFrontier
from psolve.program_kernel import Invalid


def graph_fixture(a,m):
    # This is a declared proof-graph wiring fixture, not a problem benchmark.
    l,r,_,_=setup(a);c=C.context(a,(l,r))
    lt,rt=C.task(a,l,c),C.task(a,r,c)
    goal=C.task(a,a.call('term/or',l,r),c)
    f=ProofFrontier(a,m,100)
    for t,rule,payload in ((lt,'context-assumption',(a.atom(0),)),
                           (rt,'context-assumption',(a.atom(1),)),
                           (goal,'or-left',()),(goal,'or-right',())):
        f.append_scoped(t,rule,payload,C.checked_premises(a,m,t,rule,payload))
    return f,goal,lt,rt


class InformationControls(unittest.TestCase):
    def test_live_collective_not_individual_obstruction(self):
        a,m=arena();f,g,l,r=graph_fixture(a,m)
        t=S.request(a,g,f.snapshot(),(l,r));e=finish(start(a,m,t),'evidence_candidate')
        p=e.certificate
        self.assertEqual(p.args[4].atom,'observed-collective-frontier')
        self.assertEqual(p.args[1].args[3].atom,'observed-witness')
        self.assertEqual([x.args[3].atom for x in p.args[2].args],['observed-witness']*2)
        self.assertEqual(p.args[3].args[3].atom,'observed-graph-no-route')
        self.assertIs(e.tasks.memo[t].args[1],a.call('result/observed-support',p))
        self.assertFalse(e.learn.entries);self.assertFalse(e.growth.defs)
        self.assertTrue(S.replay(a,m,t,p,CONFIG['frontier_states']))
        for row in p.args[2].args:self.assertTrue(C.replay(a,m,g,row.args[4]))

    def test_absent_baseline_not_necessity(self):
        a,m=arena();f,g,l,r=graph_fixture(a,m)
        other=C.task(a,g.args[0],C.empty(a))
        t=S.request(a,other,f.snapshot(),(l,r))
        p=finish(start(a,m,t),'evidence_candidate').certificate
        self.assertEqual(p.args[4].atom,'baseline-unresolved')

    def test_individual_blocker_and_avoidable(self):
        a,m=arena();f,g,l,r=graph_fixture(a,m)
        solo=S.request(a,g,f.snapshot(),(l,))
        self.assertEqual(S.compute(a,m,solo,100).args[4].atom,'collectively-avoidable')
        t=S.request(a,l,f.snapshot(),(r,))
        self.assertEqual(S.compute(a,m,t,100).args[4].atom,'collectively-avoidable')
        # Goal depends on both children in this admitted hyperedge.
        both=C.task(a,a.call('term/and',l.args[0],r.args[0]),l.args[1])
        f.append_scoped(both,'and-intro',(),C.checked_premises(a,m,both,'and-intro',()))
        p=S.compute(a,m,S.request(a,both,f.snapshot(),(l,r)),100)
        self.assertEqual(p.args[4].atom,'observed-obstruction-with-individual-blocker')

    def test_foreign_edge_and_result_rejected(self):
        a,m=arena();f,g,l,r=graph_fixture(a,m)
        t=S.request(a,g,f.snapshot(),(l,r));p=S.compute(a,m,t,100)
        changed=a.call('evidence/support-profile',*p.args[:4],a.symbol('baseline-unresolved'))
        with self.assertRaises(Invalid):S.replay(a,m,t,changed,100)
        wrong=S.request(a,g,f.snapshot(),(r,))
        with self.assertRaises(Invalid):S.replay(a,m,wrong,p,100)
        f.append_scoped(g,'or-left',(),(r,))
        with self.assertRaises(Invalid):S.compute(a,m,S.request(a,g,f.snapshot(),(l,)),100)

    def test_live_support_from_actual_prior_search(self):
        a,m=arena();l,r,_,named=setup(a);c=C.context(a,(named,))
        goal=C.task(a,l,c);e=finish(start(a,m,goal))
        given=C.task(a,named,c)
        t=S.request(a,goal,e.frontier.snapshot(),(given,))
        observed=finish(start(a,m,t),'evidence_candidate')
        self.assertEqual(observed.certificate.args[4].atom,'observed-obstruction-with-individual-blocker')

    def test_transport_actual_scoped_premise_requests(self):
        a,m=arena()
        # Long syntax prevents the direct local reduction from dominating
        # this explicitly conditional transport wiring control.
        lhs=T.wrap(1)
        for _ in range(36):lhs=lhs+1
        eq=a.term(lhs==37);alt=a.term(T.wrap(37)<38);g=a.term(lhs<38)
        c=C.context(a,(eq,alt));t=C.task(a,g,c)
        e=finish(start(a,m,t))
        p=e.certificate
        self.assertEqual(p.args[1].atom,C.TRANSPORT_RULE)
        self.assertTrue(C.replay(a,m,t,p))
        self.assertIn(C.task(a,eq,c),e.tasks.memo)
        self.assertIn(C.task(a,alt,c),e.tasks.memo)
        self.assertIs(e.tasks.memo[t].args[1],C.result_value(a,t))
        self.assertFalse(e.learn.entries)
        with self.assertRaises(Invalid):C.replay(a,m,C.task(a,g),p)

    def test_transport_missing_equality_or_wrong_site_rejected(self):
        a,m=arena()
        lhs=T.wrap(1)+1;eq=a.term(lhs==2);alt=a.term(T.wrap(2)<3);g=a.term(lhs<3)
        c=C.context(a,(eq,alt));t=C.task(a,g,c)
        payload=(eq,a.datum((0,)),a.atom(0))
        self.assertEqual(C.checked_premises(a,m,t,C.TRANSPORT_RULE,payload),(C.task(a,eq,c),C.task(a,alt,c)))
        altp=C.proof(a,C.task(a,alt,c),'context-assumption',(a.atom(1),),())
        with self.assertRaises(Invalid):C.replay(a,m,t,C.proof(a,t,C.TRANSPORT_RULE,payload,(altp,)))
        for bad in ((eq,a.datum((1,)),a.atom(0)),(eq,a.datum((0,)),a.atom(1))):
            with self.assertRaises(Invalid):C.checked_premises(a,m,t,C.TRANSPORT_RULE,bad)

    def test_worker_replay_fixes_original_closed_claim(self):
        from psolve.worker import replay_claim
        a,m=arena();truth=Q.const(a,True)
        original=C.task(a,a.call('term/and',truth,truth));lift=C.task(a,truth)
        e=finish(start(a,m,C.return_task(a,original,lift)))
        self.assertTrue(replay_claim(a,m,original.args[0],e.certificate))
        with self.assertRaises(Invalid):replay_claim(a,m,Q.const(a,False),e.certificate)
        assumed=C.task(a,Q.const(a,False),C.context(a,(Q.const(a,False),)))
        conditional=finish(start(a,m,assumed)).certificate
        with self.assertRaises(Invalid):replay_claim(a,m,Q.const(a,False),conditional)
        f,g,l,r=graph_fixture(a,m)
        profile=S.compute(a,m,S.request(a,g,f.snapshot(),(l,r)),100)
        with self.assertRaises(Invalid):replay_claim(a,m,g.args[0],profile)

    def cut_fixture(self):
        a,m=arena();l,_,_,named=setup(a)
        t=C.task(a,a.call('term/and',l,Q.const(a,False)),C.context(a,(named,)))
        return start(a,m,t)

    def test_actual_blocked_root_generates_cut_and_support(self):
        e=finish(self.cut_fixture(),'unresolved')
        events=e.events
        proposal=next(x for x in events if x['status']=='cut_proposed_from_blocked_edge')
        support=next(x for x in events if x['status']=='support_profile_checked')
        trial=next(x for x in events if x['status']=='cut_trial_after_observed_gap')
        self.assertEqual(proposal['support'],support['task'])
        self.assertEqual(proposal['return_task'],trial['return_task'])
        self.assertTrue(any(x['status']=='dependent_return_generated' for x in events))
        self.assertEqual(sum(x['status']=='cut_proposed_from_blocked_edge' for x in events),1)
        self.assertNotIn(e.task,e.tasks.memo)
        self.assertTrue(any(t.op=='task/support' for t in e.tasks.memo))
        self.assertTrue(any(t.op=='task/return' for t in e.tasks.unresolved))

    def test_cut_checkpoint_during_support(self):
        e=self.cut_fixture()
        for _ in range(1000):
            if any(t.op=='task/support' for t in e.tasks.active):break
            e.expand()
        self.assertTrue(any(t.op=='task/support' for t in e.tasks.active))
        a,m=e.a,e.m;a.m=None;wire=e.snapshot();taskwire=a.pack(e.task);a.m=m
        paid=m.paid;counts=dict(m.count);offset=len(e.events)
        finish(e,'unresolved');a.m=None;final=e.snapshot();a.m=m
        b,n=arena();b.m=None;other=D.Discovery.restore(b,n,b.unpack(taskwire),CONFIG,wire)
        n.paid=paid;n.count=collections.Counter(counts);b.m=n
        finish(other,'unresolved');b.m=None
        self.assertEqual(other.snapshot(),final)
        self.assertEqual(n.paid,m.paid);self.assertEqual(n.count,m.count)
        self.assertEqual(other.events,e.events[offset:])


if __name__=='__main__':unittest.main(verbosity=2)
