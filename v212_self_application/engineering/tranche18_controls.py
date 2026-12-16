"""Exposed cross-mission recursive procedure transfer; not discovery."""
import re,unittest
from tranche2_controls import arena,CONFIG
from tranche8_controls import row,finish,restore,events
from tranche15_controls import TERM
from psolve import curriculum as CU,recursive_programs as R,scoped_proof as C,discovery as D,acquisition_evidence as AE
from psolve.structural_runtime import RuntimeArena
from psolve.program_kernel import Invalid


def shifted(n):return re.sub(r'\d+',lambda x:str(int(x.group())+n),TERM)

DATA=dict(schema=CU.SCHEMA,branch_paid_cap=1_000_000,branch_steps=1000,tasks=[
    row('train',TERM),row('validate',shifted(10)),
    row('transfer',shifted(20)),row('transfer',shifted(30).replace('39==39','39==40'))])

def session(data=DATA,selective=False,reuse=True):
    a,m=arena();return CU.Curriculum(a,m,CONFIG,CU.plan(a,data),reuse=reuse,selective=selective)

def until(s,p):
    for _ in range(4000):
        if p(s):return s
        if s.done:break
        s.advance()
    raise AssertionError((s.index,s.ticks))

def inherited_wait(s):
    return s.index==2 and s.active is not None and any(j.kind=='recursive-call' and j.status=='waiting' and j.waiting.op=='task/recursive-call' for j in s.active.agenda.jobs.values())

def inherited_hits(s):
    return [s.a.value(r.args[8]).get('recursive_hits',0) for r in s.history]

class RecursiveTransferControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.full=finish(session())
        cls.selective=finish(session(selective=True))

    def test_cold_start_and_exact_publication_receipts(self):
        s=self.full;a=s.a;starts=events(s,'curriculum_task_start')
        self.assertEqual([x['inherited_recursive'] for x in starts],[0,0,1,0,1,0,1])
        self.assertTrue(all(x['initial_checked_tasks']==0 for x in starts))
        rows=CU.recursive_rows(s.catalogue);self.assertEqual(len(rows.args),1)
        key,e=rows.args[0].args;_,_,slot,records=R.entry_parts(a,e)
        first=s.history[0];self.assertIn(e,first.args[10].args)
        self.assertTrue(all(any(src.args[0] is r.args[2] and src.args[1] is first.args[0].args[1] and src.args[2].atom==0 for src in s.catalogue.args[2].args) for r in records.args))
        self.assertTrue(all(r.args[7] is s.catalogue for r in s.history))
        self.assertTrue(all(r.args[1].atom=='certified' for r in s.history[:5]))
        self.assertEqual(inherited_hits(s),[0,0,2,0,2,0,2])
        # The transferred algorithm does not prove an invalid terminal.
        self.assertEqual([r.args[1].atom for r in s.history[-2:]],['bounded','bounded'])
        self.assertTrue(all(r.args[2] is a.atom(None) for r in s.history[-2:]))
        self.assertEqual(s.selection.args[1].atom,'cold')

    def test_selective_validation_and_transfer_preserve_frozen_catalogue(self):
        s=self.selective
        self.assertGreater(inherited_hits(s)[2],0)
        self.assertTrue(all(r.args[7] is s.catalogue for r in s.history))
        self.assertEqual(s.selection.args[1].atom,'cold')
        self.assertEqual([r.args[1].atom for r in s.history],['certified']*5+['bounded']*2)
        starts=events(s,'curriculum_task_start')
        self.assertTrue(all(x['initial_checked_tasks']==0 for x in starts))
        self.assertEqual([x['inherited_recursive'] for x in starts],[0,0,1,0,1,0,1])

    def test_recipient_origin_is_not_a_solved_task(self):
        s=until(session(),lambda z:z.index==2 and z.active is not None and z.active.expansions==0)
        e=s.active;b=s.b
        self.assertFalse(e.tasks.memo)
        row,=e.recursive.inherited_rows().args;_,origin=row.args
        for record in R.entry_parts(b,origin)[3].args:
            self.assertNotIn(record.args[0],e.tasks.memo)
            self.assertIsNone(e.tasks.value_proof(record.args[0]))
        self.assertTrue(any(j.lane=='primitive' for j in e.agenda.jobs.values()))
        # The root need not match the acquired head: only an actual
        # compatible new demand opens a named recursive alternative.
        until(s,lambda z:z.active is e and bool(e.recursive.offers))
        self.assertTrue(all(q.args[1] is origin for q in e.recursive.offers))
        self.assertTrue(any(j.kind=='recursive-demand' for j in e.agenda.jobs.values()))

    def test_exact_resume_between_missions_and_open_recursive_contract(self):
        s=until(session(),lambda z:z.index==1 and z.active is None)
        t=restore(s,DATA);off=len(s.events)
        until(s,inherited_wait);until(t,inherited_wait)
        self.assertEqual(s.events[off:],t.events);self.assertEqual(s.m.paid,t.m.paid)
        u=restore(s,DATA);off=len(s.events)
        finish(s);finish(u)
        self.assertEqual(s.events[off:],u.events);self.assertEqual((s.m.paid,s.m.count),(u.m.paid,u.m.count))
        s.a.m=u.a.m=None
        self.assertEqual(s.a.pack(s.snapshot()),u.a.pack(u.snapshot()))

    def test_concrete_open_contract_rejects_changed_requests(self):
        s=until(session(),inherited_wait);e=s.active;b=s.b
        j=next(j for j in e.agenda.jobs.values() if j.kind=='recursive-call' and j.status=='waiting' and j.waiting.op=='task/recursive-call')
        st,dep,rows,contract=j.state.args;bound,first,requests,slot=contract.args
        self.assertIs(R.contract_route(b,j.task,contract,dep,rows.args),j.waiting)
        self.assertIs(j.waiting.args[1],j.task.args[1])
        self.assertTrue(R.proper(b,j.task.args[0].args[0],j.waiting.args[0].args[0]))
        wrong=b.call('recursive/open-contract',bound,first,b.seq(*reversed(requests.args)),slot)
        with self.assertRaises(Invalid):R.verify_open_contract(b,j.task,wrong,st,dep,rows.args)
        with self.assertRaises(Invalid):R.contract_route(b,j.task,wrong,dep,rows.args)

    def test_forged_origin_and_unauthorized_cold_restore_rejected(self):
        s=until(session(),inherited_wait);e=s.active;b=s.b
        k,origin=next(iter(e.recursive.inherited.items()))
        bad=b.call('definition/recursive-origin',b.symbol('forged-recursive'),*origin.args[1:])
        with self.assertRaises(Invalid):R.Book.from_transfer(b,e.m,b.seq(b.seq(k,bad)))
        original=b.m;b.m=None
        try:wire=e.snapshot();task=b.pack(e.task)
        finally:b.m=original
        c=RuntimeArena(None);_,m=arena()
        with self.assertRaises(Invalid):D.Discovery.restore(c,m,c.unpack(task),e.config,wire)
        # Exact catalogue is required, including source receipts.
        cat=b.unpack(s.a.pack(s.active_prior));ps,gs,receipts,policy,rs=cat.args
        altered=b.call('session/catalogue',ps,gs,b.seq(*receipts.args[1:]),policy,rs)
        with self.assertRaises(Invalid):CU.verify_catalogue(b,e.m,altered,e)
        changed=b.call('session/catalogue',ps,gs,receipts,policy,b.call('session/recursive',b.seq(b.seq(k,bad))))
        with self.assertRaises(Invalid):CU.verify_catalogue(b,e.m,changed,e)

    def test_recompute_and_checked_region_reuse_keep_origin_and_outcomes(self):
        s=finish(session(reuse=False));t=self.full
        def signature(z):
            a=z.a;old=a.m;a.m=None
            try:return a.pack(z.catalogue),[(r.args[1].atom,a.pack(r.args[2])) for r in z.history]
            finally:a.m=old
        self.assertEqual(signature(s),signature(t))
        self.assertGreater(inherited_hits(s)[4],0)

    def test_second_training_mission_republishes_exact_origin(self):
        tasks=[DATA['tasks'][0],row('train',shifted(50)),*DATA['tasks'][1:]]
        s=until(session(dict(DATA,tasks=tasks)),lambda z:z.index==2 and z.active is None)
        before=CU.recursive_rows(s.history[0].args[7]);after=CU.recursive_rows(s.history[1].args[7])
        self.assertIs(before,after)
        assert_telemetry=s.a.value(s.history[1].args[8])
        self.assertEqual(assert_telemetry['inherited_recursive'],1)
        self.assertGreater(assert_telemetry['recursive_hits'],0)
        self.assertFalse(any(e in s.history[1].args[10].args for k,e in (r.args for r in before.args)))


if __name__=='__main__':unittest.main()
