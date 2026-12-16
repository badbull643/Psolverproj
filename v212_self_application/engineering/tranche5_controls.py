"""Exposed structural controls, not a mathematical discovery experiment."""
import collections
import unittest
from tranche2_controls import arena,CONFIG
from psolve import terms as T, scoped_proof as C, discovery as D, syntax_growth as G
from psolve import proof_rules as Q, base_objects as O
from psolve.alias_evidence import AliasEvidence
from psolve.program_kernel import Invalid

# Deliberately exposed grammar-wiring problem. The literal equality sources
# will be proved by the engine; no source proof or macro is supplied.
CONFIG5=dict(CONFIG,syntax_terms=200,frontier_states=800)


def fixture():
    a,m=arena();x=T.var('x');z=T.wrap(0);one=T.wrap(1)
    g=T.And((z+z+z)==0,(one+one+one)==3,T.exists(x,T.integers(0,1),False))
    e=D.Discovery(a,m,C.task(a,a.term(g)),CONFIG5);e.initialize();return e


def until(e,predicate,cap=1800):
    for _ in range(cap):
        if predicate(e):return e
        if e.status!='searching':break
        e.expand()
    if not predicate(e):raise AssertionError(e.stats())
    return e


def has(e,status):return any(x['status']==status for x in e.events)


class GrammarControls(unittest.TestCase):
    def test_literal_compound_seed_not_value_evaluation(self):
        a,m=arena();compound=a.term(T.wrap(4)+5)
        root=a.call('term/eq',compound,Q.const(a,10))
        g=G.Growth(a,m,root,1,100)
        self.assertIn(compound,g.layers[0])
        self.assertNotIn(Q.const(a,9),g.pool)
        self.assertEqual(m.count['elementary_step'],0)
        self.assertFalse(g.defs);self.assertFalse(g.provenance)

    def test_actual_acquisition_from_two_checked_comparison_episodes(self):
        e=fixture();self.assertFalse(e.growth.defs)
        until(e,lambda x:has(x,'acquired_grammar_definition'))
        a=e.a;origin=e.growth.provenance[0]
        name,body,arity,old,new=O.need(origin,'definition/grammar-origin-v212',5)
        p0,t0=e.growth.example_parts(old);p1,t1=e.growth.example_parts(new)
        self.assertIsNot(p0,p1);self.assertIsNot(t0,t1)
        self.assertEqual(p0.args[0].op,'term/eq');self.assertEqual(p1.args[0].op,'term/eq')
        self.assertTrue(Q.replay(a,e.m,p0.args[0],p0));self.assertTrue(Q.replay(a,e.m,p1.args[0],p1))
        self.assertIn(name.atom,e.growth.defs)
        self.assertIn(origin,e.growth.provenance)
        observed=e.growth.acquisitions[name.atom]
        self.assertEqual(observed.args[0],origin);self.assertGreater(observed.args[1].atom,0)
        # No source value was copied into the recovered definition.
        def no_literals(b):return b[0]=='arg' or b[0]=='op' and all(no_literals(x) for x in b[2:])
        self.assertTrue(no_literals(a.value(body)))

    def test_actual_repeat_debt_release_and_new_invocation(self):
        e=until(fixture(),lambda x:has(x,'grammar_route_reopened') and has(x,'grammar_definition_invoked'))
        defer=next(r for r in e.events if r['status']=='grammar_route_deferred')
        reopen=next(r for r in e.events if r['status']=='grammar_route_reopened')
        self.assertEqual(defer['definition'],reopen['definition'])
        self.assertEqual(defer['cursor'],reopen['cursor'])
        self.assertGreaterEqual(reopen['direct_ticks'],defer['direct_ticks']+2)
        trials=e.growth.trials
        self.assertEqual([r.args[4].atom for r in trials[:2]],['exact-repeat','exact-repeat'])
        self.assertTrue(all(r.args[5].atom>0 for r in trials))
        unique=next(r for r in trials if r.args[4].atom=='new-exact-syntax')
        self.assertIn(unique.args[3],e.growth.pool)
        self.assertIn(unique.args[3],e.growth.origins)
        invocation=e.growth.origins[unique.args[3]]
        self.assertTrue(any(r['status']=='grammar_definition_invoked' and r['invocation']==e.a.pack(invocation) for r in e.events))
        self.assertTrue(any(r['status']=='admitted' and r['rule']=='exists-intro' and r['payload']==e.a.pack(e.a.seq(unique.args[3])) for r in e.events))

    def test_live_checked_equivalence_preference_retains_aliases(self):
        def resumed(e):
            if not (has(e,'grammar_route_reopened') and has(e,'grammar_definition_invoked')):return False
            return any(sum(x['status']=='worklet_slice' and x['worklet']==r['worklet'] for x in e.events[i+1:])>=2
                       for i,r in enumerate(e.events) if r['status']=='equivalent_witness_deferred')
        e=until(fixture(),resumed)
        a=e.a
        events=[r for r in e.events if r['status']=='equivalent_witness_deferred']
        self.assertTrue(events)
        self.assertEqual(len({r['worklet'] for r in events}),len(events))
        for r in events:
            prior,delayed,proposal=O.need(a.unpack(r['evidence']),'evidence/alias-deferral',3)
            l,h,path=O.need(proposal,'evidence/defer-alias-proposal',3)
            self.assertIs(l,prior.args[2]);self.assertIs(h,delayed.args[2])
            self.assertIs(l.args[1],h.args[1])
            self.assertIsNot(l.args[0],h.args[0])
            self.assertIn(l.args[0],e.growth.pool);self.assertIn(h.args[0],e.growth.pool)
            self.assertIs(e.equivalence.explain(l.args[0],h.args[0]),path)
            self.assertGreater(l.args[3].atom,0);self.assertGreater(h.args[3].atom,0)
        # At least one deferred real worklet got another actual slice,
        # not just the scheduler's paid deferral transition.
        self.assertTrue(any(sum(x['status']=='worklet_slice' and x['worklet']==r['worklet'] for x in e.events[e.events.index(r)+1:])>=2 for r in events))

    def test_named_generation_and_actual_paid_use_distinct(self):
        e=until(fixture(),lambda x:bool(x.growth.use_evidence))
        self.assertTrue(e.growth.acquisitions)
        self.assertTrue(e.growth.trials)
        use=next(iter(e.growth.use_evidence.values()))
        inv,t,j,state,work,status,reach,policy,revision=O.need(use,'evidence/grammar-use',9)
        self.assertIs(inv,e.growth.origins[inv.args[2]])
        self.assertGreater(work.atom,0);self.assertIs(policy,e.agenda.policy)
        rule,payload,needs=O.need(state.args[0],'agenda/edge',3)
        self.assertEqual(payload.args,(inv.args[2],));self.assertEqual(rule.atom,'exists-intro')
        self.assertEqual(reach.args,needs.args[:state.args[1].atom])
        self.assertTrue(any(r['status']=='grammar_named_witness_observed' for r in e.events))

    def test_unchecked_source_never_promotes(self):
        a,m=arena();g=G.Growth(a,m,Q.const(a,True),1,100)
        x=T.wrap(0);y=T.wrap(1)
        p=Q.proof(a,a.term((x+x+x)==0),'truth',(),())
        q=Q.proof(a,a.term((y+y+y)==3),'truth',(),())
        self.assertIsNone(g.observe(p));self.assertIsNone(g.observe(q))
        self.assertFalse(g.defs)

    def test_exact_checkpoint_with_retained_debt(self):
        e=until(fixture(),lambda x:bool(x.growth.deferred))
        self.assertTrue(e.aliases.rows)
        a,m=e.a,e.m;a.m=None;wire=e.snapshot();taskwire=a.pack(e.task);a.m=m
        offset=len(e.events);paid=m.paid;counts=dict(m.count)
        # Fixed further safe transitions; don't use terminal problem outcome
        # as the fixture acceptance criterion.
        for _ in range(220):
            if e.status!='searching':break
            e.expand()
        a.m=None;final=e.snapshot();a.m=m
        b,n=arena();b.m=None
        other=D.Discovery.restore(b,n,b.unpack(taskwire),CONFIG5,wire)
        n.paid=paid;n.count=collections.Counter(counts);b.m=n
        for _ in range(220):
            if other.status!='searching':break
            other.expand()
        b.m=None
        self.assertEqual(other.snapshot(),final)
        self.assertEqual(n.paid,m.paid);self.assertEqual(n.count,m.count)
        self.assertEqual(other.events,e.events[offset:])

    def test_foreign_alias_prefix_stage_rejected(self):
        e=until(fixture(),lambda x:bool(x.aliases.rows));a=e.a
        rows,deferred,dropped=O.need(e.aliases.snapshot(),'grammar/alias-evidence',3)
        j,state,p=rows.args[0].args
        t,policy,rev,now,k=p.args[1].args
        wrong=a.call('grammar/alias-demand',t,policy,rev,now,a.atom(k.atom+1))
        profile=a.call('evidence/alias-profile',p.args[0],wrong,*p.args[2:])
        invalid=a.call('grammar/alias-evidence',a.seq(a.call('evidence/witness-prefix',j,state,profile),*rows.args[1:]),deferred,dropped)
        with self.assertRaises(Invalid):AliasEvidence.restore(a,e.m,CONFIG5['frontier_states'],invalid)


if __name__=='__main__':unittest.main(verbosity=2)
