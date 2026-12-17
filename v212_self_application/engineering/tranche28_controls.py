"""CP28 structural self-application, not primary mathematical discovery."""
import unittest
from tranche2_controls import engine as base_engine,arena,CONFIG as BASE_CONFIG
from tranche3_controls import finish as finish_structural
from psolve.discovery import Discovery
from tranche15_controls import finish,until
from tranche6_controls import exact_resume
from tranche20_controls import lit,ref,tup,typ
from tranche23_controls import TRANSFER
from psolve import construction as GC,construction_policy as SP,scoped_proof as C,proof_rules as Q
from psolve.task_runtime import TaskRuntime
from psolve.program_kernel import Invalid
from psolve.residual_unified import Stop
from psolve.meta_policy import TrialOuterStop

# Preserve CP28's exposed eager-trial controls as an explicit ablation.
CONFIG=dict(BASE_CONFIG,construction_policy_economics=False,structural_strategy_composition=False)
def engine(term):
    e=base_engine(term);e.config=dict(e.config,construction_policy_economics=False,structural_strategy_composition=False);e.tasks.memo.enabled=False;return e
def start(a,m,t):
    e=Discovery(a,m,t,CONFIG);e.initialize();return e

def events(e,status):return [x for x in e.events if x['status']==status]
def policies(e):return [r for q,r in e.tasks.memo.items() if q.op=='task/construction-policy']
def syntheses(e):return [r for q,r in e.tasks.memo.items() if q.op=='task/synthesize']

def revision_fixture():
    # Exposed structural control: the root asks for five typed return
    # descriptors using two actual proof results. No policy is supplied.
    # On the third demand the first receipt is for the exact anchor; the
    # checked return contract therefore refuses it. The second is legal.
    a,m=arena()
    def eq(x,y):return C.task(a,a.call('term/eq',Q.const(a,x),Q.const(a,y)))
    p0,p1=eq(1,1),eq(2,2)
    anchors=(eq(3,4),eq(4,5),p0,eq(5,6),eq(6,7))
    types=a.seq(typ(a,'receipt'),typ(a,'receipt'));pattern=a.call('synth/return-for')
    steps=(lit(a,p0),lit(a,p1))+tuple(a.call('build/synthesize',lit(a,q),lit(a,types),tup(a,ref(a,0),ref(a,1)),lit(a,pattern)) for q in anchors)
    t=a.call('task/build',anchors[0],a.seq(*steps),ref(a,6))
    return start(a,m,t)

class ConstructionSelfOptimizationControls(unittest.TestCase):
    def test_actual_nested_proof_debts_generate_shared_policy(self):
        e=finish(engine(TRANSFER));a=e.a
        self.assertEqual(e.status,'unresolved');self.assertIsNone(e.certificate)
        self.assertEqual(len(events(e,'construction_policy_demand')),2)
        self.assertEqual(len(policies(e)),1)
        r,=policies(e);t=r.args[0];p=r.args[2]
        rows=p.args[1].args;self.assertEqual(p.args[3].atom,'checked-prefix-improvement')
        self.assertEqual([x.args[1].args[0].atom for x in rows],[4,1])
        self.assertEqual(rows[1].args[-1].args[1].args,rows[0].args[-1].args[1].args[:1])
        self.assertLess(rows[1].args[4].atom,rows[0].args[4].atom)
        self.assertLess(rows[1].args[5].atom,rows[0].args[5].atom)
        eco=SP.economics(a,p);self.assertGreater(eco.args[3].atom,1)
        self.assertEqual(len(events(e,'construction_policy_consumed')),2)
        rr=[x for x in syntheses(e) if x.args[2].args[1].op=='worklet/synthesis-frontier']
        self.assertEqual(len(rr),2);self.assertTrue(all(x.args[2].args[1].args[5] is r for x in rr))
        self.assertTrue(any(x.args[0] is not t.args[1] for x in rr))
        self.assertFalse(e.tasks.active);self.assertFalse(e.tasks._construction_policy_arms)
        with self.assertRaises(Invalid):e.tasks.value_proof(t)

    def test_actual_policy_revises_its_own_failed_prefix(self):
        e=finish_structural(revision_fixture(),'evidence_candidate');a=e.a
        p0,p1=policies(e);r0,r1,r2,r3,r4=syntheses(e)
        self.assertEqual([p.args[0].args[6].args[0].atom for p in (p0,p1)],[1,2])
        self.assertIs(p1.args[0].args[-1],p0)
        self.assertEqual([p.args[2].args[3].atom for p in (p0,p1)],['checked-prefix-improvement']*2)
        s=r2.args[2].args[1];self.assertTrue(SP.rolled(r2,p0));self.assertEqual(s.args[3].atom,1)
        self.assertEqual(s.args[6].atom,GC.cap(r2.args[0]))
        self.assertEqual(len(events(e,'construction_policy_rollback')),1)
        self.assertEqual(len(events(e,'construction_policy_reused')),1)
        for r in (r3,r4):
            s=r.args[2].args[1]
            self.assertIs(s.args[5],p1);self.assertEqual(s.args[6].atom,2)
            GC.binding(a,r.args[0],r.args[2],e.tasks.memo)
        self.assertFalse(e.tasks.active);self.assertFalse(e.tasks._construction_policy_arms)

    def test_exact_resume_inside_trial_and_rollback(self):
        for pred in (
            lambda e:any(j.kind=='construction-policy' and len(j.state.args[0].args)==1 for j in e.agenda.jobs.values()),
            lambda e:bool(events(e,'construction_policy_rollback')),
            lambda e:len(events(e,'construction_policy_checked'))==2,
        ):
            e=until(revision_fixture(),pred);exact_resume(e,1500)
            self.assertEqual(e.status,'evidence_candidate')
            self.assertEqual(len(policies(e)),2)

    def test_foreign_cost_row_and_policy_predecessor_refused(self):
        e=finish_structural(revision_fixture(),'evidence_candidate');a=e.a
        old,new=policies(e);t,p=old.args[0],old.args[2]
        base,candidate=p.args[1].args
        bogus=a.call(candidate.op,*candidate.args[:4],a.atom(candidate.args[4].atom-1),*candidate.args[5:])
        wrong=a.call(p.op,t,a.seq(base,bogus),*p.args[2:])
        with self.assertRaises(Invalid):SP.binding(a,t,wrong,e.tasks.memo,verify=True)
        badtask=a.call(new.args[0].op,*new.args[0].args[:-1],a.atom(None))
        with self.assertRaises(Invalid):SP.parts(a,badtask,e.tasks.memo)
        with self.assertRaises(Invalid):SP.selected(a,new.args[0].args[1],old,{})
        # Installation must be runtime-owned; well-shaped but unexecuted
        # rows cannot be installed in a new active task group.
        z=until(revision_fixture(),lambda z:any(j.kind=='construction-policy' for j in z.agenda.jobs.values()))
        j=next(j for j in z.agenda.jobs.values() if j.kind=='construction-policy')
        with self.assertRaises(Invalid):z.tasks.complete_construction_policy(j.task,(z.a.atom(None),z.a.atom(None)))

    def test_outer_trial_budget_cannot_be_swallowed(self):
        e=until(revision_fixture(),lambda z:any(j.kind=='construction-policy' for j in z.agenda.jobs.values()))
        j=next(j for j in e.agenda.jobs.values() if j.kind=='construction-policy')
        old=e.m.cap;e.m.cap=e.m.paid+400
        try:
            with self.assertRaises(Stop):e.tasks.construction_policy_arm(j.task,j.task.args[5])
        finally:e.m.cap=old
        self.assertNotIn(j.task,e.tasks.memo)
        self.assertIs(e.a.m,e.m);self.assertFalse(e.a.frozen_export)
        self.assertFalse(e.tasks._construction_policy_arms)

    def test_guard_exclusion_only_for_exact_checked_candidate_family(self):
        a,m=arena()
        def eq(x,y):return C.task(a,a.call('term/eq',Q.const(a,x),Q.const(a,y)))
        anchor,other,target=eq(1,1),eq(2,2),eq(3,3)
        q=GC.request(a,anchor,(typ(a,'proof-request'),),(other,),
                     a.call('synth/type',a.call('type/result-of',target,typ(a,'object'))))
        e=finish_structural(start(a,m,q),'unresolved')
        ev,=events(e,'construction_frontier_excluded')
        proof=a.unpack(ev['evidence']);_,state,rows=proof.args
        self.assertTrue(rows.args);self.assertIs(proof,GC.exclusion(a,q,state,e.tasks.memo))
        self.assertTrue(all(e.tasks.memo[r.args[0]] is r for r in rows.args))
        self.assertNotIn(q,e.tasks.memo);self.assertNotIn(target,e.tasks.memo)
        # Replacing one checked guard failure with a timeout destroys the
        # exclusion; it cannot be offered as a theorem or impossibility.
        attempt=state.args[4].args[0]
        bad=a.call('synth/attempt',attempt.args[0],a.symbol('cutoff'),a.atom(None))
        s=a.call(state.op,*state.args[:4],a.seq(bad,*state.args[4].args[1:]),*state.args[5:])
        self.assertIsNone(GC.exclusion(a,q,s,e.tasks.memo))

    def test_incumbent_keeps_actual_proof_debts(self):
        direct=engine(TRANSFER);direct.config=dict(direct.config,structural_self_optimization=False);finish(direct)
        live=finish(engine(TRANSFER))
        self.assertFalse(policies(direct));self.assertEqual(live.status,direct.status)
        self.assertEqual([x['plans'] for x in events(live,'information_plans_generated')],
                         [x['plans'] for x in events(direct,'information_plans_generated')])
        # Compare the independently generated concrete debts, not interleaving.
        import json
        def debts(e):return sorted(json.dumps(x['request'],sort_keys=True) for x in events(e,'information_debt_request') if x['dependency_status']=='open')
        self.assertEqual(debts(live),debts(direct))

if __name__=='__main__':unittest.main(verbosity=2)
