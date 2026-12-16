"""Exposed structural equivalence wiring only; not discovery problems.

False conditional premises are deliberately allowed in these engineering
fixtures; no claim is certified without its exact context.
"""
import collections
import unittest
from tranche2_controls import arena,CONFIG
from tranche3_controls import start,finish
from tranche20_controls import lit,ref,tup
from psolve import class_matching as CM,scoped_proof as C,proof_rules as Q,terms as T
from psolve.discovery import Discovery
from psolve.program_kernel import Invalid


def fixture(a,*,other_scope=False,missing=False,repeat=False):
    x=T.wrap(1)+1;y=T.wrap(2);z=T.wrap(4)-2
    eq1=a.term(y==x);eq2=a.term(y==z)
    source=a.term((z+7)<(z-9))
    goal=a.term((x+7)<(x-9))
    later=a.term((x+7)<(y-9))
    c=C.context(a,(eq1,eq2,source))
    c2=C.context(a,(eq1,eq2,source,Q.const(a,True))) if other_scope else c
    t0,t1,t2=(C.task(a,g,c) for g in (eq1,eq2,source))
    target=C.task(a,goal,c2)
    calls=(t0,t2,target) if missing else (t0,t1,t2,target)
    if repeat:calls+=(C.task(a,later,c),)
    anchor=C.task(a,Q.const(a,False),c)
    q=a.call('task/build',anchor,a.seq(*(lit(a,t) for t in calls)),tup(a,*(ref(a,i) for i in range(len(calls)))))
    return q,calls


class ClassMatchControls(unittest.TestCase):
    def test_actual_transitive_congruence_at_two_sites(self):
        a,m=arena();q,calls=fixture(a);e=start(a,m,q)
        self.assertFalse(e.class_matches.has_state())
        finish(e,'evidence_candidate')
        self.assertEqual(len(e.class_matches.sources),2)
        self.assertEqual(len(e.class_matches.uses),1)
        use=e.class_matches.uses[0];offer,r,cost=use.args
        demand,source,rows=offer.args[0].args
        # The actual primitive route reaches an intermediate comparison,
        # whose shorter three-link match wins. The original full match
        # remains valid but is unnecessary for this exact settled demand.
        self.assertIs(source,e.tasks.memo[calls[-2]])
        self.assertEqual(len(rows.args),3)
        self.assertEqual([a.value(row.args[2]) for row in rows.args],[(0,0),(1,0),(1,0)])
        self.assertEqual([row.args[3].atom for row in rows.args],[0,1,0])
        self.assertIs(e.tasks.memo[calls[-1]].args[2].args[3].args[0],r.args[2])
        retired=[row for row in e.class_matches.retired if row.args[0].args[0].args[0] is calls[-1]]
        self.assertEqual(len(retired),1)
        self.assertIs(retired[0].args[1],e.tasks.memo[calls[-1]])
        self.assertEqual(len(retired[0].args[0].args[0].args[2].args),4)
        self.assertTrue(any(ev['status']=='class_match_covered_by_other_route' for ev in e.events))
        self.assertEqual({row.args[1] for row in rows.args},{e.tasks.memo[calls[0]],e.tasks.memo[calls[1]]})
        self.assertIs(r,e.tasks.memo[demand]);self.assertTrue(C.replay(a,m,demand,r.args[2]))
        self.assertGreater(cost.atom,0);self.assertGreater(offer.args[1].atom,0)
        self.assertFalse(e.learn.entries);self.assertFalse(e.growth.defs)
        graph=next(iter(e.class_matches.graphs.values()))
        self.assertEqual(len(graph.nodes),3);self.assertEqual(len(graph.edges),2)
        self.assertEqual(len([ev for ev in e.events if ev['status']=='scoped_equality_link_checked']),2)
        self.assertFalse(e.equivalence.nodes) # conditional equality never leaks globally
        with self.assertRaises(Invalid):C.replay(a,m,C.task(a,demand.args[0]),r.args[2])

    def test_no_checked_path_or_foreign_scope_cannot_match(self):
        for flags in (dict(other_scope=True),dict(missing=True)):
            a,m=arena();q,calls=fixture(a,**flags);e=finish(start(a,m,q),'unresolved')
            self.assertFalse(e.class_matches.uses);self.assertNotIn(calls[-1],e.tasks.memo)
            self.assertFalse(e.equivalence.nodes)
            # Presence of an assumption or rejected route does not index an equality.
            if flags.get('missing'):self.assertEqual(len(e.class_matches.sources),1)

    def test_multiple_distinct_representations_remain_concrete(self):
        a,m=arena();q,calls=fixture(a,repeat=True);e=finish(start(a,m,q),'evidence_candidate')
        self.assertEqual(len(e.class_matches.uses),2)
        first,second=e.class_matches.uses
        self.assertIs(second.args[0].args[0].args[1],first.args[1])
        self.assertIsNot(first.args[1].args[0],second.args[1].args[0])
        self.assertIs(e.tasks.memo[calls[-2]].args[2].args[3].args[0],first.args[1].args[2])
        self.assertIs(e.tasks.memo[calls[-1]].args[2].args[3].args[0],second.args[1].args[2])
        self.assertIsNot(e.tasks.memo[calls[-2]],e.tasks.memo[calls[-1]])
        for t in calls:self.assertIn(t,e.tasks.memo)
        graph=next(iter(e.class_matches.graphs.values()))
        self.assertEqual(len(graph.nodes),3)
        self.assertEqual(len({graph.find(graph.ids[x]) for x in graph.nodes}),1)
        # Only the same comparison head may share through this matching
        # mechanism; an unrelated head is not equivalent work.
        g=calls[-1].args[0];other=C.task(a,a.call('term/ne',*g.args),calls[-1].args[1])
        self.assertIsNone(e.class_matches.offer(other,e.tasks.memo))

    def test_exact_pause_ready_for_class_reconstruction(self):
        a,m=arena();q,calls=fixture(a,repeat=True);e=start(a,m,q)
        for _ in range(1000):
            if any(j.state.op=='worklet/context-class-match' for j in e.agenda.jobs.values()):break
            e.expand()
        else:self.fail('no actual offered continuation')
        a.m=None;wire=e.snapshot();taskwire=a.pack(q);a.m=m
        paid=m.paid;counts=dict(m.count);begin=len(e.events)
        finish(e,'evidence_candidate');a.m=None;final=e.snapshot();a.m=m
        b,n=arena();b.m=None;other=Discovery.restore(b,n,b.unpack(taskwire),CONFIG,wire)
        n.paid=paid;n.count=collections.Counter(counts);b.m=n
        finish(other,'evidence_candidate');b.m=None
        self.assertEqual(other.snapshot(),final);self.assertEqual(n.paid,m.paid);self.assertEqual(n.count,m.count)
        self.assertEqual(other.events,e.events[begin:])

    def test_malformed_path_and_source_and_checkpoint_rejected(self):
        a,m=arena();q,calls=fixture(a);e=finish(start(a,m,q),'evidence_candidate')
        o=e.class_matches.offers[0];plan=o.args[0];t,source,rows=plan.args;first=rows.args[0]
        graph=next(iter(e.class_matches.graphs.values()))
        wrong=a.call('evidence/class-rewrite',first.args[0],first.args[1],a.datum((1,0)),*first.args[3:])
        bad=a.call('evidence/class-match-plan',t,source,a.seq(wrong,*rows.args[1:]))
        with self.assertRaises(Invalid):CM.reconstruct(a,m,graph,bad,e.tasks.memo)
        fake=a.call('task/result',source.args[0],source.args[1],a.call('proof/no'))
        bad=a.call('evidence/class-match-plan',t,fake,rows)
        with self.assertRaises(Invalid):CM.reconstruct(a,m,graph,bad,e.tasks.memo)
        with self.assertRaises(Invalid):CM.reconstruct(a,m,graph,plan,{})
        sources,offers,uses,retired=e.class_matches.snapshot().args
        bad=a.call('library/class-matches',a.seq(sources.args[0]),offers,uses,retired)
        with self.assertRaises(Invalid):CM.Book.restore(a,m,bad,e.tasks.memo)
        bad_retired=a.call('evidence/class-match-retired',retired.args[0].args[0],e.tasks.memo[calls[0]])
        bad=a.call('library/class-matches',sources,offers,uses,a.seq(bad_retired))
        with self.assertRaises(Invalid):CM.Book.restore(a,m,bad,e.tasks.memo)

    def test_bounded_steps_and_no_unproved_or_non_numeric_congruence(self):
        a,m=arena();q,calls=fixture(a);e=finish(start(a,m,q),'evidence_candidate')
        graph=next(iter(e.class_matches.graphs.values()))
        x=calls[0].args[0].args[1];z=calls[1].args[0].args[1]
        u,v=x,z
        for _ in range(4):u=a.call('term/add',u,x);v=a.call('term/add',v,z)
        g,h=a.call('term/lt',u,Q.const(a,0)),a.call('term/lt',v,Q.const(a,0))
        with self.assertRaises(Invalid):CM.align(a,m,graph,g,h)
        # Different syntax constructors (absent a checked path) cannot be
        # matched even when their literal arguments happen to coincide.
        g,h=a.call('term/lt',a.call('term/add',x,x),Q.const(a,0)),a.call('term/lt',a.call('term/sub',x,x),Q.const(a,0))
        with self.assertRaises(Invalid):CM.align(a,m,graph,g,h)
        # Scoped Boolean equality is a checked conditional statement but
        # not an admitted numeric transport edge.
        eq=a.call('term/eq',Q.const(a,True),Q.const(a,False));c=C.context(a,(eq,))
        t=C.task(a,eq,c);other=finish(start(a,m,t))
        self.assertFalse(other.class_matches.sources)

    def test_same_value_samples_or_assumptions_do_not_seed_graph(self):
        a,m=arena();q,calls=fixture(a);e=start(a,m,q)
        self.assertFalse(e.class_matches.sources);self.assertFalse(e.class_matches.graphs)
        # A receipt containing a plausible statement, without the common
        # runtime's checked memo, cannot introduce a class.
        t=calls[0];p=C.proof(a,t,'context-assumption',(a.atom(0),),())
        r=a.call('task/result',t,C.result_value(a,t),p)
        self.assertFalse(e.class_matches.observe(r,e.tasks.memo))
        self.assertFalse(e.class_matches.graphs)
        self.assertIsNone(e.class_matches.offer(calls[-1],e.tasks.memo))


if __name__=='__main__':unittest.main(verbosity=2)
