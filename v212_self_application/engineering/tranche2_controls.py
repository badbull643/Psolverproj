"""V190 structural scheduling controls; NOT mathematical discovery problems."""
import collections
import pathlib
import sys
import time
import unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'strict_source'))
from psolve import base_engine as B, base_objects as O, proof_rules as Q, discovery as D, mission as M, residual_unified as U
from psolve.task_runtime import TaskRuntime
from psolve.worklets import Worklets
from psolve.structural_runtime import RuntimeArena
from psolve.program_kernel import Invalid

CONFIG=dict(paid_cap=4_000_000,wall_seconds=20,syntax_cost=1,syntax_terms=200,
            proof_steps=32,frontier_states=400,checkpoint_every=10,
            memory_bytes=256*1024*1024,library_cap=32)

def arena():
    m=U.Meter(CONFIG['paid_cap'],time.monotonic()+CONFIG['wall_seconds'])
    return RuntimeArena(m),m

def engine(term):
    a,m=arena()
    task=B.mission_task(a,dict(schema=M.SCHEMA,kind='evaluate',parameters={},term=term))
    e=D.Discovery(a,m,task,CONFIG);e.initialize();return e

def finish(e):
    for _ in range(1000):
        if e.status!='searching':break
        e.expand()
    if e.status!='certificate_candidate':raise AssertionError(e.stats())
    return e

def root_verify(e):Q.replay(e.a,e.m,e.root,e.certificate)

class WorkletControls(unittest.TestCase):
    def test_two_paths_share_exact_pending_child(self):
        e=finish(engine('(True and True) or (True and True)'))
        stats=e.stats()
        self.assertGreaterEqual(stats['shared_pending_hits'],1)
        self.assertGreaterEqual(stats['worklets_suspended'],3)
        self.assertGreaterEqual(stats['worklets_resumed'],3)
        self.assertGreaterEqual(stats['worklets_cancelled'],1)
        events=e.events
        pending=[r for r in events if r['status']=='shared_open_task']
        self.assertEqual(len(pending),1)
        task=pending[0]['task']
        self.assertEqual(sum(r['status']=='task_opened' and r['task']==task for r in events),1)
        self.assertEqual(sum(r['status']=='task_checked_result' and r['task']==task for r in events),1)
        self.assertEqual(sum(r['status']=='worklet_resumed' and r.get('dependency')==task for r in events),2)
        self.assertEqual(e.tasks.active,[]);self.assertEqual(e.tasks.links,{})
        root_verify(e)

    def test_losing_branch_is_cancelled_not_failed(self):
        e=finish(engine('(True or True) or (True and (False or True))'))
        abandoned=[r for r in e.events if r['status']=='task_abandoned_unneeded']
        self.assertGreater(len(abandoned),0)
        for r in abandoned:
            self.assertFalse(any(s['status']=='task_bounded_unresolved' and s['task']==r['task'] for s in e.events))
        self.assertEqual(e.tasks.active,[]);self.assertEqual(e.agenda.jobs,{})
        root_verify(e)

    def test_failed_alternative_does_not_poison_other(self):
        e=finish(engine('(False and True) or (True and True)'))
        self.assertGreater(e.failed_count,0)
        root_verify(e)
        self.assertEqual(e.tasks.active,[])

    def test_pending_graph_cycle_detection_and_shared_child(self):
        a,m=arena();r=TaskRuntime(a,m,100,lambda _:None)
        ts=[r.proof_task(a.call('term/const',a.atom(i))) for i in range(4)]
        keys=[a.call('worklet/id',a.atom(i)) for i in range(6)]
        self.assertEqual(r.request(None,ts[0]),('open',ts[0]))
        self.assertEqual(r.request(ts[0],ts[1],keys[0]),('open',ts[1]))
        self.assertEqual(r.request(ts[0],ts[2],keys[1]),('open',ts[2]))
        self.assertEqual(r.request(ts[1],ts[3],keys[2]),('open',ts[3]))
        self.assertEqual(r.request(ts[2],ts[3],keys[3]),('pending',ts[3]))
        self.assertEqual(r.dependents(ts[3]),(keys[2],keys[3]))
        self.assertEqual(r.request(ts[3],ts[0],keys[4]),('cycle',None))
        self.assertEqual(r.request(ts[3],ts[1],keys[5]),('cycle',None))
        r.detach(keys[2]);self.assertTrue(r.demanded(ts[3]))
        with self.assertRaises(Invalid):r.cancel(ts[3])
        r.detach(keys[3]);self.assertFalse(r.demanded(ts[3]));r.cancel(ts[3])
        self.assertNotIn(ts[3],r.unresolved)
        self.assertEqual(r.request(ts[1],ts[3],keys[2]),('open',ts[3]))

    def test_bounded_outcome_can_reopen(self):
        a,m=arena();r=TaskRuntime(a,m,100,lambda _:None)
        t=r.proof_task(Q.const(a,False))
        r.request(None,t);r.abandon_proof(t,'bounded control')
        self.assertEqual(r.request(None,t),('unresolved',None))
        r.reopen(t)
        self.assertEqual(r.request(None,t),('open',t))
        self.assertNotIn(t,r.memo)

    def test_paid_scheduler_competing_continuations(self):
        a,m=arena();events=[];w=Worklets(a,m,100,events.append)
        t=a.call('task/structural-control');w.open_group(t,1,0)
        j1=w.spawn(t,'primitive','producer',a.call('control/p'),0)
        j2=w.spawn(t,'learned','producer',a.call('control/l'),0)
        j=w.take();self.assertIs(j,j1);before=m.paid;m.pay('fixture_structural_work',100);w.after_step(j,before)
        self.assertGreater(j1.priority,j2.priority)
        j=w.take();self.assertIs(j,j2);before=m.paid;m.pay('fixture_structural_work',3);w.after_step(j,before)
        self.assertEqual(w.take(),j2)
        self.assertEqual(m.count['fixture_structural_work'],103)
        self.assertEqual(j1.spent,100);self.assertEqual(j2.spent,3)

    def test_backpressure_does_not_starve_other_lane(self):
        a,m=arena();w=Worklets(a,m,100,lambda _:None)
        t=a.call('task/structural-control');w.open_group(t,1,0)
        gen=w.spawn(t,'primitive','producer',a.call('control/p'),0)
        learned=w.spawn(t,'learned','producer',a.call('control/l'),0)
        rows=[w.spawn(t,'primitive','edge',a.call('control/e',a.atom(i)),0) for i in range(w.width)]
        self.assertIs(w.take(),gen);self.assertTrue(w.backpressure(gen))
        self.assertIs(w.take(),learned)
        w.remove(rows[0],cancel=True)
        self.assertEqual(gen.status,'ready');self.assertEqual(w.throttled,1)

    def test_checkpoint_while_two_worklets_wait_on_one_exact_task(self):
        e=engine('(True and True) or (True and True)')
        for _ in range(100):
            if any(len(v)>=2 for v in e.tasks.parents.values()):break
            e.expand()
        self.assertTrue(any(len(v)>=2 for v in e.tasks.parents.values()))
        a=e.a;m=e.m;a.m=None;wire=e.snapshot();taskwire=a.pack(e.task);a.m=m
        start=len(e.events);paid=m.paid;counts=dict(m.count)
        finish(e);a.m=None;final=e.snapshot();a.m=m
        b,n=arena();b.m=None;t=b.unpack(taskwire)
        other=D.Discovery.restore(b,n,t,CONFIG,wire);n.paid=paid;n.count=collections.Counter(counts);b.m=n
        finish(other);b.m=None
        self.assertEqual(other.snapshot(),final)
        self.assertEqual(n.paid,m.paid);self.assertEqual(n.count,m.count)
        self.assertEqual(other.events,e.events[start:])

    def test_tampered_waiter_binding_rejected(self):
        e=engine('(True and True) or (True and True)')
        for _ in range(100):
            if any(len(v)>=2 for v in e.tasks.parents.values()):break
            e.expand()
        self.assertTrue(any(len(v)>=2 for v in e.tasks.parents.values()))
        a=e.a;a.m=None;state=a.unpack(e.snapshot())
        fields=list(O.need(state,'search/v212-fusion-snapshot',18))
        taskfields=list(O.need(fields[6],'runtime/task-graph',6))
        links=list(taskfields[4].args)
        k,parent,child=links[0].args
        # Deliberately create an invalid self-dependency in one preserved
        # worklet link. This is test-only manipulation, never an input route.
        links[0]=a.seq(k,parent,parent)
        taskfields[4]=a.seq(*links);fields[6]=a.call('runtime/task-graph',*taskfields)
        wire=a.pack(a.call('search/v212-fusion-snapshot',*fields))
        with self.assertRaises(Invalid):D.Discovery.restore(a,e.m,e.task,CONFIG,wire)
        a.m=e.m

    def test_live_acquired_program_worklets_compete(self):
        term='((True or False) and (True or (True and False))) and ((True or (False or False)) and (True or (False and False)))'
        e=engine(term)
        self.assertEqual(len(e.learn.entries),0);self.assertFalse(e.growth.defs)
        finish(e)
        self.assertGreater(len(e.learn.entries),0)
        self.assertTrue(any(r['status']=='worklet_created' and r.get('kind')=='program' for r in e.events))
        self.assertTrue(any(r['status']=='worklet_slice' and r.get('kind')=='program' for r in e.events))
        self.assertTrue(any(r['status']=='worklet_slice' and r.get('kind')=='edge' for r in e.events))
        root_verify(e)

    def test_acquired_request_uses_same_bounded_task_table(self):
        term='((True or False) and (True or (True and False))) and (False or ((True and True) and True))'
        e=engine(term)
        self.assertEqual(len(e.learn.entries),0)
        finish(e)
        req=[r for r in e.events if r['status']=='acquired_program_request']
        self.assertTrue(any(r['dependency_status']=='unresolved' for r in req))
        self.assertGreater(e.learned_rejected,0)
        root_verify(e)

    def test_policy_and_measured_evidence_are_b_objects(self):
        e=finish(engine('(True and True) or (True and True)'))
        a=e.a;w=e.agenda
        self.assertEqual(w.policy.op,'strategy/worklet-policy')
        self.assertEqual(w.evidence_dropped,0)
        slices=[r for r in e.events if r['status']=='worklet_slice']
        self.assertEqual(len(slices),len(w.evidence))
        for event,row in zip(slices,w.evidence):
            self.assertEqual(row.op,'evidence/worklet-slice')
            self.assertIs(row.args[0],w.policy)
            self.assertEqual(row.args[1].args[0].atom,event['worklet'])
            self.assertEqual(row.args[5].atom,event['delta'])
            self.assertEqual(row.args[6].atom,event['worklet_paid'])
        self.assertEqual(e.m.count['worklet_evidence_record'],len(w.evidence))

    def test_root_unresolved_exhausts_only_bounded_alternatives(self):
        e=engine('False or False')
        for _ in range(100):
            if e.status!='searching':break
            e.expand()
        self.assertEqual(e.status,'unresolved')
        self.assertIsNone(e.certificate)
        self.assertEqual(e.tasks.active,[])
        self.assertEqual(e.agenda.jobs,{})
        self.assertIn(e.task,e.tasks.unresolved)
        self.assertNotIn(e.task,e.tasks.memo)

if __name__=='__main__':unittest.main(verbosity=2)
