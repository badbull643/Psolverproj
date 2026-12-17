"""CP40 exposed structural dispatch and checked continuation controls.

No mathematical procedures are supplied; services return ordinary B data.
"""
import unittest,collections
from tranche2_controls import arena,CONFIG
from tranche3_controls import finish
from tranche6_controls import exact_resume
from tranche20_controls import inp,lit,ref,tup,typ
from tranche21_controls import root
from tranche24_controls import fixture
from psolve import base_objects as O,dependent_build as DB,scoped_proof as C,proof_rules as Q,strategy_handoff as SH
from psolve.discovery import Discovery
from psolve.worklets import Worklets,RETURN_INTERVAL,agenda_parts
from psolve.task_runtime import TaskRuntime
from psolve.program_kernel import Invalid

FLAGS=dict(direct_typed_requests=True,checked_continuations=True,structural_handoffs=True)
CFG=dict(CONFIG,**FLAGS)

def build_fixture(a):
    anchor,d,boxed,values,calls=fixture(a)
    # All eight kinds can be passed as generic object data, not proved facts.
    pair=a.make('pair',(a.atom('k'),a.symbol('tag')))
    data=a.seq(a.atom(5),a.symbol('tag'),a.call('object/known',pair),a.make('list',(pair,)),a.make('set',(pair,)),a.make('record',(pair,)),pair)
    identity=DB.service_definition(a,(typ(a,'object'),),(),inp(a,0),typ(a,'object'))
    generic=DB.service_task(a,anchor,identity,(data,))
    nested=root(a,anchor,(calls[0],generic))
    q=root(a,anchor,(nested,calls[1],calls[2]))
    return q,nested,generic,data,anchor,calls

def live(config=CFG):
    a,m=arena();q,nested,generic,data,anchor,calls=build_fixture(a)
    e=Discovery(a,m,q,config);e.initialize()
    return e,nested,generic,data,anchor,calls

class ContinuationControls(unittest.TestCase):
    def test_checked_return_cannot_be_starved_by_cheap_worklets(self):
        a,m=arena();events=[];w=Worklets(a,m,100,events.append,checked_continuations=True)
        rt=TaskRuntime(a,m,100,lambda _:None)
        t=rt.proof_task(Q.const(a,False));dep=rt.proof_task(Q.const(a,True))
        rt.request(None,t);w.open_group(t,1,0)
        expensive=w.spawn(t,'primitive','producer',a.call('control/expensive',dep),0)
        cheap=w.spawn(t,'learned','producer',a.call('control/cheap'),0)
        self.assertIs(w.take(),expensive)
        prior=m.paid;m.pay('fixture_expensive_work',10000)
        self.assertEqual(rt.request(t,dep,expensive.key),('open',dep))
        w.suspend(expensive,dep);w.after_step(expensive,prior)
        rt.complete_proof(dep,C.proof(a,dep,'truth',(),()))
        self.assertIs(rt.detach(expensive.key),dep)
        paid_priority=expensive.priority;spent=expensive.spent
        w.wake(expensive.key,dep,checked=dep in rt.memo)
        self.assertEqual(expensive.priority,paid_priority);self.assertEqual(expensive.spent,spent)
        self.assertIn(expensive.key,w.return_ready)
        # A real checked receipt, not a fabricated task result, backs the grant.
        state=w.snapshot();f=Worklets.restore(a,m,100,lambda _:None,state,checked_continuations=True,memo=rt.memo)
        self.assertIs(f.snapshot(),state)
        fields=state.args;credit,rows=fields[7].args
        bad=a.call('worklet/agenda',*fields[:7],a.call('worklet/checked-returns',credit,a.seq(a.seq(expensive.key,a.atom(expensive.ticket),t))))
        with self.assertRaises(Invalid):Worklets.restore(a,m,100,lambda _:None,bad,checked_continuations=True,memo=rt.memo)
        for i in range(RETURN_INTERVAL):
            j=w.take()
            if j is expensive:break
            self.assertIs(j,cheap)
            p=m.paid;m.pay('fixture_cheap_work');w.after_step(j,p)
        else:self.fail('checked return starved')
        self.assertNotIn(expensive.key,w.return_ready)
        self.assertEqual(expensive.priority,paid_priority)
        self.assertGreater(m.count['worklet_return_consume'],0)
        self.assertTrue(any(r['status']=='worklet_checked_return_dispatched' for r in events))

    def test_failed_return_and_cancel_do_not_receive_reservations(self):
        a,m=arena();w=Worklets(a,m,100,lambda _:None,checked_continuations=True)
        t=a.call('task/control');dep=a.call('task/blocked')
        w.open_group(t,1,0);j=w.spawn(t,'primitive','producer',a.call('control/run'),0)
        self.assertIs(w.take(),j);w.suspend(j,dep);w.wake(j.key,dep,checked=False)
        self.assertFalse(w.return_ready)
        self.assertIs(w.take(),j);w.suspend(j,dep);w.wake(j.key,dep,checked=True)
        self.assertIn(j.key,w.return_ready);w.remove(j,cancel=True);self.assertFalse(w.return_ready)

    def test_type_direct_dispatch_and_real_return_checkpoint(self):
        e,nested,generic,data,anchor,calls=live();a=e.a
        for _ in range(200):
            if e.agenda.return_ready:break
            e.expand()
        self.assertTrue(e.agenda.return_ready)
        self.assertTrue(all(dep in e.tasks.memo for _,dep in e.agenda.return_ready.values()))
        self.assertEqual(len(agenda_parts(e.agenda.snapshot())),7)
        exact_resume(e,1000)
        self.assertEqual(e.status,'evidence_candidate')
        self.assertIs(e.tasks.memo[generic].args[1].args[0],data)
        self.assertNotIn(anchor,e.tasks.memo)
        with self.assertRaises(Invalid):e.tasks.value_proof(generic)
        dispatched={a.unpack(x['task']) for x in e.events if x['status']=='direct_typed_request_dispatched'}
        self.assertIn(nested,dispatched);self.assertIn(generic,dispatched)
        self.assertTrue(set(calls[:3])<=dispatched)
        self.assertFalse(any(SH.is_projection(t) for t in e.tasks.memo))
        self.assertTrue(all(r.args[0] is t for t,r in e.tasks.memo.items()))
        self.assertFalse(e.agenda.return_ready)

    def test_ordinary_proof_handoff_retained(self):
        a,m=arena();g=a.call('term/and',Q.const(a,True),Q.const(a,True));q=C.task(a,g)
        e=Discovery(a,m,q,CFG);e.initialize()
        finish(e)
        self.assertTrue(any(x['status']=='structural_handoff_used' for x in e.events))
        self.assertTrue(C.replay(a,m,q,e.certificate))
        self.assertFalse(any(x['status']=='direct_typed_request_dispatched' and a.unpack(x['task']).op=='task/prove' for x in e.events))
if __name__=='__main__':unittest.main()
