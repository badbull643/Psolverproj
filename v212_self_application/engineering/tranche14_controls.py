"""Exposed typed-construction and blocked-obligation wiring, NOT discovery."""
import unittest
from tranche2_controls import arena,CONFIG
from tranche6_controls import exact_resume
from psolve import typed_repair as R, scoped_proof as C, proof_rules as Q, terms as T, discovery as D, base_objects as O
from psolve.program_kernel import Invalid

class DirectOnly(D.Discovery):
    # Engineering ablation only. The strict primary worker uses Discovery.
    def propose_repair(self,j,edge,k,reason):pass

def fixture(target=4,independent=False,cls=D.Discovery,cost=0):
    a,m=arena();x=T.var('x');p=T.wrap(0) if independent else x
    t=C.task(a,a.term(T.exists(x,T.integers(0,9),p+p==target)))
    e=cls(a,m,t,dict(CONFIG,syntax_cost=cost));e.initialize();return e

def until(e,pred):
    for _ in range(1700):
        if pred(e):return e
        if e.status!='searching':break
        e.expand()
    if not pred(e):raise AssertionError(e.stats())
    return e

def finish(e):
    return until(e,lambda z:z.status!='searching')

def repairs(e):return [q for q in e.tasks.memo if q.op=='task/repair']
def events(e,s):return [x for x in e.events if x['status']==s]

class TypedRepairControls(unittest.TestCase):
    def test_real_open_obligation_builds_checked_alternative(self):
        e=fixture();a=e.a
        self.assertFalse(e.learn.entries);self.assertFalse(e.growth.defs)
        initial=set(e.growth.pool);finish(e)
        self.assertEqual(e.status,'certificate_candidate');self.assertTrue(C.replay(a,e.m,e.root_task,e.certificate))
        q,=repairs(e);r=e.tasks.memo[q]
        self.assertIs(r.args[1],R.binding(a,e.m,q,r.args[2],e.tasks.memo))
        parent,edge,prefix,failure,ts,fs=R.parts(a,e.m,q,e.tasks.memo)
        self.assertIs(parent,e.root_task);self.assertIs(prefix,e.tasks.memo[edge.args[2].args[0]])
        self.assertEqual(failure.atom,'all available bounded alternatives exhausted')
        pattern=ts[0].args[2];self.assertIs(pattern.args[0],pattern.args[1]);self.assertEqual(pattern.args[0].op,'repair/hole')
        winning=e.certificate.args[2].args[0]
        self.assertNotIn(winning,initial);self.assertNotIn(winning,e.growth.seen)
        self.assertTrue(any(row.args[2] is winning for row in r.args[1].args[0].args))
        idx=lambda kind:next(i for i,v in enumerate(e.events) if v['status']==kind)
        self.assertLess(idx('typed_repair_task_generated'),idx('typed_repair_candidates_checked'))
        self.assertLess(idx('typed_repair_candidates_checked'),idx('typed_repair_candidate_proposed'))
        self.assertTrue(any(v['status']=='admitted' and v['rule']=='exists-intro' and v['payload']==a.pack(a.seq(winning)) for v in e.events))
        self.assertFalse(e.tasks.active)

    def test_ablation_preserves_original_bounded_route(self):
        direct=finish(fixture(cls=DirectOnly));self.assertEqual(direct.status,'unresolved')
        self.assertIsNone(direct.certificate);self.assertFalse(repairs(direct))
        live=finish(fixture());self.assertEqual(live.status,'certificate_candidate')
        self.assertGreater(live.m.count['repair_template_trial'],0) # actual repair work

    def test_unresolved_is_not_counterexample_or_proof(self):
        e=finish(fixture(target=7));self.assertEqual(e.status,'unresolved')
        self.assertIsNone(e.certificate);self.assertTrue(events(e,'typed_repair_candidate_proposed'))
        q,=repairs(e)
        with self.assertRaises(Invalid):e.tasks.value_proof(q)
        with self.assertRaises(Invalid):C.replay(e.a,e.m,e.root_task,e.tasks.memo[q].args[2])
        self.assertFalse(e.tasks.active)

    def test_coincidental_literal_match_is_not_bound_occurrence(self):
        e=finish(fixture(independent=True))
        self.assertEqual(e.status,'unresolved')
        self.assertTrue(events(e,'typed_repair_declined'))
        self.assertFalse(events(e,'typed_repair_task_generated'))
        self.assertFalse(repairs(e))

    def test_sorted_unification_multiple_ids_branch_copy_and_shared_holes(self):
        a,m=arena();h=a.call('repair/hole',a.atom(0),a.symbol('N'));k=a.call('repair/hole',a.atom(1),a.symbol('N'))
        p=a.call('term/add',a.call('term/mul',h,k),h);one=Q.const(a,1);two=Q.const(a,2)
        v=a.call('term/add',a.call('term/mul',one,two),one);env={h:one}
        matches=R.match(a,m,p,v,env)
        self.assertEqual(env,{h:one});self.assertEqual(matches,{h:one,k:two})
        self.assertIs(R.fill(a,m,p,matches),v)
        bad=a.call('term/add',a.call('term/mul',one,two),two)
        self.assertIsNone(R.match(a,m,p,bad,{}))
        for bindings in ({h:one},{h:h,k:two},{h:Q.const(a,True),k:two},{h:a.term(T.var('x')),k:two}):
            with self.assertRaises(Invalid):R.fill(a,m,p,bindings)
        self.assertEqual(m.count['elementary_step'],0)

    def test_forged_prefix_pool_and_candidate_rejected(self):
        e=finish(fixture());a=e.a;q,=repairs(e);r=e.tasks.memo[q]
        with self.assertRaises(Invalid):R.parts(a,e.m,q,{})
        fields=list(q.args);fields[5]=a.seq(Q.const(a,123456))
        forged=a.call('task/repair',*fields)
        with self.assertRaises(Invalid):R.verify_pool(a,e.m,forged,e.growth.pool)
        rows=r.args[2].args[1]
        tampered=a.call('evidence/typed-repair',q,a.seq(*reversed(rows.args)))
        with self.assertRaises(Invalid):R.binding(a,e.m,q,tampered,e.tasks.memo)
        # Context/parent exactness is enforced by the actual runtime.
        with self.assertRaises(Invalid):e.tasks.request(None,q)

    def test_exact_resume_while_repair_task_pending(self):
        e=until(fixture(),lambda z:any(q.op=='task/repair' for q in z.tasks.active))
        self.assertTrue(any(j.kind=='producer' and j.lane=='repair' and j.status=='waiting' for j in e.agenda.jobs.values()))
        exact_resume(e,1000);self.assertEqual(e.status,'certificate_candidate')

    def test_exact_resume_after_candidate_edge_opens(self):
        e=until(fixture(),lambda z:any(j.kind=='edge' and j.lane=='repair' and j.status=='waiting' for j in z.agenda.jobs.values()))
        self.assertTrue(repairs(e))
        exact_resume(e,1000);self.assertEqual(e.status,'certificate_candidate')
