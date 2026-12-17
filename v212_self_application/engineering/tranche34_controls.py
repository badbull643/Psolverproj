"""Exposed capability integration controls, not mathematical discovery."""
import unittest
from collections import Counter
from tranche2_controls import engine,CONFIG,arena
from tranche5_controls import until
from tranche6_controls import exact_resume,alternate
from tranche15_controls import finish,TERM as RECURSIVE
from tranche16_controls import TERM as INFORMATION
from psolve import strategy_handoff as SH, operation_algebra as A, scoped_proof as C
from psolve.program_kernel import Invalid
from psolve.discovery import Discovery
from psolve import proof_rules as Q

def enabled(e):
    e.config=dict(e.config,structural_handoffs=True)
    e.tasks.strategy_config=e.config
    return e

def rows(e,status):return [r for r in e.events if r['status']==status]
def projections(e):return [(q,r) for q,r in e.tasks.memo.items() if SH.is_projection(q)]
def value_roles(e):return {r['value_kind'] for r in rows(e,'structural_strategy_value_used')}

class LiveHandoffControls(unittest.TestCase):
    def test_cold_acquisition_and_ordinary_exact_transfer(self):
        e=enabled(engine('(True and True) or (True and True)'))
        self.assertFalse(e.learn.entries);self.assertFalse(e.growth.defs)
        self.assertFalse(projections(e))
        until(e,lambda e:any(j.waiting and SH.is_projection(j.waiting) for j in e.agenda.jobs.values()))
        exact_resume(e,1000)
        self.assertEqual(e.status,'certificate_candidate')
        self.assertTrue(C.replay(e.a,e.m,e.root_task,e.certificate))
        self.assertTrue(rows(e,'structural_handoff_used'))
        self.assertTrue(rows(e,'structural_strategy_name_reused'))
        for r in rows(e,'structural_strategy_name_reused'):
            a=e.a;name=a.unpack(r['name']);q=a.unpack(r['invocation']);d=A.from_origin(a,name,e.tasks.memo).args[3]
            self.assertIs(q.args[1],d)
            self.assertIn(q,e.tasks.memo)
        for q,r in projections(e):
            with self.assertRaises(Invalid):e.tasks.value_proof(q)
        self.assertFalse(e.tasks.active)

    def test_information_collective_plan_representation_and_return(self):
        e=enabled(engine(INFORMATION))
        until(e,lambda e:any(j.kind=='information-demand' and j.waiting and j.waiting.op=='task/service' for j in e.agenda.jobs.values()))
        exact_resume(e,1000)
        baseline=finish(engine(INFORMATION))
        self.assertEqual(e.status,baseline.status)
        self.assertEqual(e.status,'unresolved')
        self.assertTrue({'evidence/open-information','evidence/representation','information/plan'}<=value_roles(e))
        self.assertTrue(any(r['dependency']=='task/return' for r in rows(e,'structural_handoff_used')))
        self.assertTrue(any(r['dependency']=='task/build' for r in rows(e,'structural_handoff_used')))
        # All live profile read values are exact checked receipts, not a
        # new truth authority. Both original bounded debts stay observable.
        self.assertEqual({str(r['request']) for r in rows(e,'information_debt_request') if r['dependency_status']=='open'},
                         {str(r['request']) for r in rows(baseline,'information_debt_request') if r['dependency_status']=='open'})
        self.assertTrue(rows(e,'representation_question_consumed'))
        self.assertTrue(any(len(c.args)>1 for q,r in e.tasks.memo.items() if q.op=='task/information' for c in r.args[2].args[2].args[0].args[3].args))
        self.assertTrue(rows(e,'structural_strategy_name_reused'))

    def test_acquired_recursive_program_is_actual_strategy_value(self):
        e=enabled(engine(RECURSIVE))
        until(e,lambda e:any(j.kind=='recursive-call' and j.waiting and j.waiting.op=='task/service' for j in e.agenda.jobs.values()))
        exact_resume(e,1000)
        self.assertEqual(e.status,'certificate_candidate')
        # The same-name child is actually requested; the ordinary proof
        # may win the competition before recursive proof adoption.
        self.assertTrue(rows(e,'recursive_self_request'))
        self.assertTrue(e.recursive.entries)
        self.assertIn('definition/capability',value_roles(e))
        self.assertTrue(C.replay(e.a,e.m,e.root_task,e.certificate))

    def test_grammar_and_scheduler_selection_in_one_live_root(self):
        e=enabled(alternate(3,1))
        until(e,lambda e:any(j.kind=='policy-request' and j.waiting and j.waiting.op=='task/service' and e.tasks.memo.get(j.state.args[0]) is not None for j in e.agenda.jobs.values()),cap=1500)
        exact_resume(e,100)
        self.assertIsNotNone(e.meta_selection)
        self.assertIn('strategy/worklet-policy',value_roles(e))
        self.assertTrue(e.growth.defs)
        if not any(r['source_kind']=='grammar/invocation' for r in rows(e,'structural_strategy_value_used')):
            until(e,lambda e:any(r['source_kind']=='grammar/invocation' for r in rows(e,'structural_strategy_value_used')),cap=1500)
        self.assertTrue(rows(e,'grammar_definition_invoked'))
        self.assertTrue(rows(e,'equivalent_witness_deferred'))
        self.assertTrue(e.agenda.policy is e.meta_selection.args[3] or e.meta_lease==0)

    def test_generic_operation_requests_on_heterogeneous_B_and_scope(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False))
        x=a.call('strategy/arbitrary',a.atom('new'),a.seq(a.symbol('payload')))
        y=a.call('grammar/arbitrary',a.atom('different'))
        q=SH.observation_demand(a,anchor,'transform',(x,a.atom(1),y))
        e=Discovery(a,m,q,dict(CONFIG,structural_handoffs=True));e.initialize();finish(e)
        self.assertEqual(e.status,'evidence_candidate')
        r=e.tasks.memo[q];obs=r.args[1].args[1].args[1].args[0]
        self.assertIs(A.checked_observation(a,obs,'transform',e.tasks.memo),a.call('strategy/arbitrary',y,x.args[1]))
        with self.assertRaises(Invalid):e.tasks.value_proof(q)

    def test_unowned_or_changed_projection_rejected(self):
        e=finish(enabled(engine('(True and True) or (True and True)')));a=e.a
        q,r=projections(e)[0];source,pos=q.args[2].args;expected=source.children[pos.atom]
        self.assertIs(SH.checked(a,q,r,e.tasks.memo,expected)[0],expected)
        with self.assertRaises(Invalid):SH.checked(a,q,r,{},expected)
        with self.assertRaises(Invalid):SH.checked(a,q,r,e.tasks.memo,a.atom('foreign'))

if __name__=='__main__':unittest.main(verbosity=2)
