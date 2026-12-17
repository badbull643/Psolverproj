"""CP33: actual recursive B strategy tasks and acquired executable names."""
import unittest
from tranche29_controls import population,return_population,complete,events,policies
from tranche32_controls import mixed,with_episode
from tranche15_controls import until
from tranche6_controls import exact_resume
from psolve import strategy_tasks as ST,strategy_episode as SE,construction as GC,operation_algebra as A
from psolve.program_kernel import Invalid
from psolve.base_objects import Arena

def enable(e,width=1):
    e.config=dict(e.config,strategy_episode_width=width,strategy_recursive_tasks=True)
    e.tasks.strategy_config=e.config;e.strategy_episode=SE.Book(e.a,width)
    return e

def original_outputs(e,baseline):
    # Compare the actual checked outputs of ordinary requests, excluding
    # the new strategy constructor synthesis. Match by exact portable B key.
    a=e.a;old=a.m;a.m=None
    try:
        qv=[(Arena.pack(a,q),Arena.pack(a,r.args[1].args[1].args[1].args[0])) for q,r in e.tasks.memo.items() if q.op=='task/synthesize']
    finally:a.m=old
    b=baseline.a;old=b.m;b.m=None
    try:
        expected=[(Arena.pack(b,q),Arena.pack(b,r.args[1].args[1].args[1].args[0])) for q,r in baseline.tasks.memo.items() if q.op=='task/synthesize']
    finally:b.m=old
    assert all(pair in qv for pair in expected)
    return len(expected)

class RecursiveStrategyControls(unittest.TestCase):
    def test_recursive_live_tasks_construct_and_reuse_definition(self):
        e=complete(enable(mixed(0),2));a=e.a;memo=e.tasks.memo;t=e.strategy_episode.request
        sr=memo[t];p=sr.args[2];report=p.args[4];definition=p.args[5]
        self.assertIs(report,e.strategy_episode.report);self.assertIs(sr.args[1].args[0],report.args[3])
        self.assertEqual(len([q for q in memo if q.op==ST.KINDS[2]]),4)
        self.assertEqual(len([q for q in memo if q.op==ST.KINDS[1]]),3)
        self.assertEqual(len([q for q in memo if q.op==ST.KINDS[0]]),1)
        self.assertEqual(len(events(e,'recursive_strategy_definition_used')),1)
        q=p.args[2];source=memo[q]
        self.assertIs(source.args[1].args[0],definition)
        self.assertIs(p.args[3].args[1],definition)
        self.assertIs(p.args[6].args[1],definition)
        composition,invocation=p.args[7:9]
        self.assertIs(composition.args[2].args[0],definition)
        constructed=memo[composition].args[1].args[1].args[1].args[0]
        composed=A.checked_observation(a,constructed,'compose',memo)
        self.assertIs(invocation.args[1],composed)
        observation=memo[invocation].args[1].args[0]
        self.assertIs(A.checked_observation(a,observation,'count',memo),a.atom(2))
        self.assertIs(observation.args[1].args[0],report.args[3].args[0])
        # A real composed service read the previously checked route-builder
        # call through the common exact task graph, not an evaluator.
        self.assertTrue(any(z['status']=='shared_task_result' and z['task']==a.pack(source.args[1].args[1].args[0]) for z in e.events))
        val=memo[p.args[6]].args[1].args[0]
        self.assertEqual([x.op for x in val.args],['strategy/worklet-policy','task/construction-policy'])
        # Admit actual acquired definition by the existing operation-name
        # mechanism, not a new mathematical or strategy-specific host.
        name=a.call('synth/checked-task-name',q,definition)
        self.assertIs(A.from_origin(a,name,memo).args[3],definition)
        self.assertEqual(original_outputs(e,complete(mixed(0))),30)
        self.assertFalse(e.learn.entries);self.assertFalse(e.growth.defs)
        self.assertFalse(e.tasks.active);self.assertIsNone(e.strategy_episode.coordinator)
        self.assertEqual(len(events(e,'strategy_episode_terminal')),1)
        with self.assertRaises(Invalid):e.tasks.value_proof(t)

    def test_exact_resume_between_real_arms(self):
        e=until(enable(population(12)),lambda e:any(q.op==ST.KINDS[2] for q in e.tasks.memo))
        self.assertIsNotNone(e.strategy_episode.coordinator);self.assertIsNone(e.strategy_episode.report)
        self.assertEqual(sum(q.op==ST.KINDS[2] for q in e.tasks.memo),1)
        exact_resume(e,1000)
        self.assertEqual(e.status,'evidence_candidate')
        self.assertEqual(original_outputs(e,complete(population(12))),12)
        self.assertEqual(len([q for q in e.tasks.memo if q.op==ST.KINDS[2]]),2)
        self.assertEqual(e.strategy_episode.report.args[2].atom,0)

    def test_resume_after_search_settlement_before_dispatch(self):
        e=until(enable(population(12)),lambda e:e.strategy_episode.request in e.tasks.memo)
        self.assertIsNone(e.strategy_episode.report)
        self.assertIsNotNone(e.strategy_episode.coordinator)
        exact_resume(e,1000)
        self.assertEqual(e.status,'evidence_candidate')
        self.assertIsNotNone(e.strategy_episode.report)

    def test_return_selects_direct_and_keeps_old_outcomes(self):
        e=complete(enable(return_population()))
        self.assertEqual(e.strategy_episode.report.args[2].atom,1)
        self.assertFalse(policies(e));self.assertFalse(events(e,'construction_policy_rollback'))
        self.assertEqual(original_outputs(e,complete(return_population(mode='disabled'))),36)

    def test_foreign_request_and_child_receipt_refused(self):
        e=until(enable(population(12)),lambda e:any(q.op==ST.KINDS[2] for q in e.tasks.memo))
        a=e.a;t=e.strategy_episode.request;ep=t.args[1];region=ST.children(a,t)[0];left,right=ST.children(a,region)
        self.assertFalse(ST.allowed_parent(a,t,left))
        self.assertFalse(ST.allowed_parent(a,e.root_task,right))
        with self.assertRaises(Invalid):e.tasks.request(e.root_task,right,owner=a.call('worklet/id',a.atom(99999)))
        with self.assertRaises(Invalid):ST.next_request(a,region,(e.tasks.memo[left],e.tasks.memo[left]),e.tasks.memo)
        bad=a.call(region.op,region.args[0],ep,a.atom(1),a.atom(3))
        with self.assertRaises(Invalid):ST.parts(a,bad)

    def test_actual_local_cap_retains_incomplete_arms(self):
        e=enable(return_population());e.m.cap=700000
        e=until(e,lambda e:e.strategy_episode.report is not None)
        report=e.strategy_episode.report
        self.assertEqual(report.args[2].atom,0)
        self.assertTrue(any(r.args[1].atom=='incomplete' for r in report.args[1].args))
        self.assertFalse(e.strategy_episode.direct)
        self.assertTrue(all(r.args[7] is e.a.atom(None) for r in report.args[1].args if r.args[1].atom=='incomplete'))
        self.assertLessEqual(e.m.paid,e.m.cap)

if __name__=='__main__':unittest.main(verbosity=2)
