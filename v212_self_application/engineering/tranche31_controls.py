"""CP31 exposed structural composition, exact names and economics controls."""
import hashlib,json,unittest
from tranche2_controls import arena
from tranche6_controls import exact_resume
from tranche15_controls import until
from tranche29_controls import population,return_population,complete,events,policies,syntheses
from psolve import strategy_composition as SC,construction_policy as SP,construction as GC,operation_algebra as A
from psolve.base_objects import Arena
from psolve.program_kernel import Invalid


def arm(family,composition=True,mode='economic',representation=True,n=36):
    kw=dict(n=n,mode=mode,representation=representation,composition=composition)
    return complete(return_population(**kw) if family=='return' else population(family=family,**kw))


def raw_outputs(e):
    # Compare actual checked output B, not a proof or service-request
    # representation that the experiment intentionally changes.
    a=e.a;outer=a.m;a.m=None
    try:return [Arena.pack(a,r.args[1].args[1].args[1].args[0]) for r in syntheses(e)]
    finally:a.m=outer


class StrategyCompositionControls(unittest.TestCase):
    def test_actual_compared_strategy_is_exact_local_receipt(self):
        e=arm('tagged',n=12);a=e.a;memo=e.tasks.memo
        r,=policies(e);c,=memo.names.values()
        report=memo.reports[r]
        body,n,k,paid,observed,admitted,arms,total=report.args
        self.assertIs(body,c);self.assertTrue(admitted.atom)
        self.assertGreater(n.atom,k.atom);self.assertGreater(observed.atom*(n.atom-k.atom-1),paid.atom)
        self.assertEqual(total.atom,paid.atom+arms.atom)
        name,chosen,fallback=c.args;pos,digest,kind=name.args
        outer=a.m;a.m=None
        try:
            wire=Arena.pack(a,r)
            self.assertEqual(len(wire['nodes']),n.atom)
            self.assertEqual(hashlib.sha256(json.dumps(wire,sort_keys=True,separators=(',',':')).encode()).hexdigest(),digest.atom)
            self.assertEqual(len(Arena.pack(a,c)['nodes']),k.atom)
        finally:a.m=outer
        self.assertIs(tuple(memo.values())[pos.atom],r)
        self.assertIs(SC.resolve(a,c,memo),r)
        self.assertIs(chosen,r.args[2].args[2])
        for bad in (a.call(c.op,a.call(name.op,pos,a.atom('bad'),kind),chosen,fallback),
                    a.call(c.op,name,r.args[0].args[5],fallback),
                    a.call(c.op,name,chosen,a.call(fallback.op,a.atom(2),fallback.args[1]))):
            with self.assertRaises(Invalid):SC.resolve(a,bad,memo)
        with self.assertRaises(Invalid):SC.resolve(a,c,dict(memo))
        # Every compact frontier is replayed against the original full graph.
        uses=[s for s in syntheses(e) if s.args[2].args[1].op=='worklet/synthesis-frontier']
        self.assertGreater(len(uses),1)
        for s in uses:
            self.assertIs(s.args[2].args[1].args[5],c)
            self.assertIs(GC.binding(a,s.args[0],s.args[2],memo),s.args[1])
        with self.assertRaises(Invalid):e.tasks.value_proof(r.args[0])

    def test_checked_source_projection_refuses_foreign_or_wrong_definition(self):
        e=arm('observe',n=12);a=e.a
        r=next(r for r in syntheses(e) if any(x.op=='synth/checked-task-name' for x in r.args[2].args[1].args[1].args))
        o=next(x for x in r.args[2].args[1].args[1].args if x.op=='synth/checked-task-name')
        source,d=o.args
        self.assertIs(A.from_origin(a,o,e.tasks.memo).args[3],d)
        with self.assertRaises(Invalid):A.from_origin(a,o,{})
        with self.assertRaises(Invalid):A.from_origin(a,a.call(o.op,source,a.atom('wrong')),e.tasks.memo)
        p,=policies(e)
        for sample in p.args[0].args[4].args:
            self.assertEqual(sample.op,'strategy/frontier-source')
            self.assertIs(SP.sample_receipt(a,sample,e.tasks.memo),e.tasks.memo[sample.args[0]])

    def test_recursive_fallback_preserves_failed_attempt_and_checked_return(self):
        e=arm('return');a=e.a;memo=e.tasks.memo;p,=policies(e)
        r=next(r for r in syntheses(e) if SP.rolled(r,p,a,memo))
        s=r.args[2].args[1];c=s.args[5]
        self.assertEqual(c.op,'strategy/guarded-composition')
        self.assertGreater(s.args[6].atom,c.args[1].args[0].atom)
        self.assertLessEqual(s.args[6].atom,GC.cap(r.args[0]))
        self.assertIn(s.args[4].args[0].args[1].atom,('guard','unresolved','cycle','cutoff'))
        self.assertIs(GC.binding(a,r.args[0],r.args[2],memo),r.args[1])
        # An exhausted prefix extends again only as far as the incumbent;
        # the actual live rollback above is one successful extension.
        current=c.args[1].args[0].atom;cap=GC.cap(r.args[0])
        while current<cap:
            self.assertEqual(SC.next_prefix(a,c,current,cap,memo),current+1)
            current+=1
        with self.assertRaises(Invalid):SC.next_prefix(a,c,cap,cap,memo)
        self.assertEqual(len(events(e,'construction_policy_rollback')),1)

    def test_two_recursive_extensions_on_actual_failed_prefixes(self):
        e=complete(return_population(42,rollback_at=30,repeat_first=2));a=e.a;memo=e.tasks.memo;p,=policies(e)
        r=next(r for r in syntheses(e) if SP.rolled(r,p,a,memo));s=r.args[2].args[1]
        self.assertEqual(s.args[3].atom,2);self.assertEqual(s.args[6].atom,3)
        self.assertEqual(len(events(e,'construction_policy_rollback')),2)
        self.assertEqual([x.args[1].atom for x in s.args[4].args],['unresolved','unresolved'])
        self.assertTrue(all(x.args[2] is a.atom(None) for x in s.args[4].args))
        self.assertIs(GC.binding(a,r.args[0],r.args[2],memo),r.args[1])

    def test_exact_resume_after_composition_and_after_actual_rollback(self):
        for pred in (lambda e:bool(e.tasks.memo.names),lambda e:bool(events(e,'construction_policy_rollback'))):
            e=until(return_population(),pred)
            exact_resume(e,2000)
            self.assertEqual(e.status,'evidence_candidate')

    def test_matched_whole_structural_populations(self):
        for family in ('tagged','observe','return'):
            e=arm(family);base=arm(family,False)
            self.assertEqual(len(syntheses(e)),36)
            self.assertEqual(raw_outputs(e),raw_outputs(base))
            self.assertLess(e.m.paid,base.m.paid)
            self.assertTrue(e.tasks.memo.names)
            self.assertFalse(base.tasks.memo.names)
            self.assertEqual(e.status,base.status)

    def test_cold_engine_no_strategy_definition_or_reference(self):
        a,m=arena();from psolve.discovery import Discovery
        from tranche2_controls import engine
        e=engine('True');self.assertFalse(e.tasks.memo.names);self.assertFalse(e.tasks.memo.reports)
        self.assertFalse(e.learn.entries);self.assertFalse(e.growth.defs)

if __name__=='__main__':unittest.main(verbosity=2)
