"""CP27 exposed structural controls, not mathematical discovery."""
import unittest
from tranche23_controls import TRANSFER,reports,reps,TERM
from tranche16_controls import fixture
from tranche2_controls import engine
from tranche15_controls import finish,until
from tranche6_controls import exact_resume
from psolve import reasoning_bridge as RB,construction as GC,operation_algebra as A,representation_tasks as RP
from psolve import dependent_build as DB,scoped_proof as C,information_tasks as I,proof_rules as Q
from psolve.program_kernel import Invalid


def events(e,status):return [x for x in e.events if x['status']==status]

def run(enabled=True):
    e=engine(TRANSFER);e.config=dict(e.config,structural_reasoning=enabled)
    return finish(e)

class ReasoningBridgeControls(unittest.TestCase):
    def test_endogenous_debts_and_fresh_acquired_execution(self):
        e=run();a=e.a
        ds=events(e,'structural_reasoning_demand');ss=events(e,'structural_reasoning_selected')
        self.assertEqual(len(ds),4);self.assertEqual(len(ss),4)
        self.assertEqual(e.status,'unresolved');self.assertIsNone(e.certificate)
        self.assertFalse(engine(TRANSFER).learn.entries);self.assertFalse(engine(TRANSFER).growth.defs)
        for row in ds:
            task=a.unpack(row['task']);info=e.tasks.memo[task];plan=a.unpack(row['plan'])
            rep=e.tasks.memo[a.call('task/representation',task.args[0],info)]
            debt=a.unpack(row['request']);leaf=debt.args[0]
            self.assertIs(debt,RB.demand(a,e.m,info,rep,plan,plan.args[0].args.index(leaf),e.tasks.memo))
            self.assertIs(a.unpack(row['assessments']),RB.assessments(a,e.m,info,leaf,e.tasks.memo))
            self.assertGreaterEqual(len(debt.args[2].args),2)
            self.assertTrue(all(r in task.args[3].args for r in debt.args[2].args))
            self.assertTrue(any(leaf in cut.args for cut in info.args[2].args[2].args[0].args[3].args))
        definitions=[]
        for row in ss:
            record=a.unpack(row['synthesis']);d=record.args[0];request=a.unpack(row['request'])
            self.assertIs(request,RB.chosen(a,d,record,e.tasks.memo))
            self.assertTrue(any(x['request']==row['request'] and x['dependency_status']=='open' for x in events(e,'information_debt_request')))
            self.assertNotIn(request,e.tasks.memo)
            with self.assertRaises(Invalid):e.tasks.value_proof(d)
            definitions.append(record.args[1].args[0])
        # Second observed graph uses an earlier executable definition on
        # fresh actual inputs. No prior concrete receipt is passed as answer.
        # Actual result certificate's frozen collection, rather than the
        # internal register layout, is the authoritative name provenance.
        rr=a.unpack(ss[2]['synthesis']);origins=rr.args[2].args[1].args[1]
        self.assertTrue(any(x.args[-1] in definitions[:2] for x in origins.args))
        self.assertTrue(any(r.args[0].op=='task/service' and r.args[0].args[1] in definitions[:2] and r.args[0].args[0] is rr.args[0].args[0] for r in e.tasks.memo.values()))
        self.assertFalse(e.tasks.active)

    def test_direct_incumbent_and_matched_terminal(self):
        base=run(False);live=run()
        self.assertFalse(events(base,'structural_reasoning_demand'))
        self.assertEqual(base.status,live.status)
        self.assertEqual([x['plans'] for x in events(base,'information_plans_generated')],
                         [x['plans'] for x in events(live,'information_plans_generated')])
        self.assertEqual([x['request'] for x in events(base,'information_debt_request') if x['dependency_status']=='open'],
                         [x['request'] for x in events(live,'information_debt_request') if x['dependency_status']=='open'])
        self.assertGreater(live.m.paid,base.m.paid)

    def test_exact_resume_synthesis_and_consumed_return(self):
        for target in ('task/synthesize','task/return'):
            e=until(engine(TRANSFER),lambda z:any(j.kind=='information-demand' and j.status=='waiting' and j.waiting.op==target for j in z.agenda.jobs.values()))
            exact_resume(e,1500);self.assertEqual(e.status,'unresolved')

    def test_cheaper_alternative_is_actually_tried_then_incumbent(self):
        # A larger elementary equality proof and a smaller equality proof
        # are both observed in the same scope; no synthetic input receipts.
        term=TERM.replace('2==2','2+2==4')
        e=finish(engine(term));a=e.a
        self.assertEqual(e.status,'unresolved');self.assertIsNone(e.certificate)
        self.assertEqual(len(events(e,'structural_reasoning_fallback')),2)
        for row in events(e,'structural_reasoning_demand'):
            info=e.tasks.memo[a.unpack(row['task'])];plan=a.unpack(row['plan'])
            original=plan.args[1].args[0];d=a.unpack(row['request'])
            proposal=RB.chosen(a,d,e.tasks.memo[d],e.tasks.memo)
            self.assertIsNot(original,proposal)
            costs={x.args[1].args[0]:x.args[-1].atom for x in a.unpack(row['assessments']).args}
            self.assertLess(costs[proposal.args[1]],costs[original.args[1]])
            opened=[a.unpack(x['request']) for x in events(e,'information_debt_request') if x['dependency_status']=='open']
            self.assertLess(opened.index(proposal),opened.index(original))
            self.assertNotIn(proposal,e.tasks.memo)
            self.assertNotIn(original,e.tasks.memo)
        e=until(engine(term),lambda z:any(j.kind=='information-demand' and j.state.args[-1].op=='reasoning/fallback' for j in z.agenda.jobs.values()))
        exact_resume(e,1500)

    def test_exact_linked_representation_qualifies_single_lift(self):
        # Explicit legal graph fixture from earlier CP16 coverage. Only its
        # graph/debt labels are handwired; source receipt is actual checked
        # evidence. This control does not claim live discovery.
        e,t,l,r=fixture();a=e.a;rt=e.tasks
        q=a.call('task/information',*t.args[:4],a.seq(l,r))
        owner=a.call('worklet/id',a.atom(500));anchor=q.args[0]
        self.assertEqual(rt.request(None,anchor)[0],'open')
        self.assertEqual(rt.request(anchor,q,owner=owner)[0],'open')
        info=rt.complete_information(q);self.assertIs(rt.detach(owner),q)
        p=RP.task(a,info);self.assertEqual(rt.request(anchor,p,owner=owner)[0],'open')
        rep=rt.complete_representation(p);self.assertIs(rt.detach(owner),p)
        for plan in I.plans(a,e.m,q,info.args[2]).args:
            leaf=plan.args[0].args[0]
            d=RB.demand(a,e.m,info,rep,plan,0,rt.memo)
            self.assertIsNotNone(d)
            source,=d.args[2].args
            assessment,=RB.assessments(a,e.m,info,leaf,rt.memo).args
            self.assertIs(assessment.args[1],source)
            self.assertEqual(assessment.args[-2].atom,0)
            self.assertTrue(any(x.args[0] is source and leaf in x.args[1:3] for x in info.args[2].args[4].args))
            observed=A.observe(a,'return-descriptor',(leaf,source),rt.memo)
            self.assertTrue(GC.matches(a,d,observed.args[2],rt.memo))
            with self.assertRaises(Invalid):rt.value_proof(p)

    def test_wrong_lift_goal_scope_foreign_receipt_and_proof_refused(self):
        e=run();a=e.a
        row=events(e,'structural_reasoning_selected')[0];rec=a.unpack(row['synthesis']);d=rec.args[0];q=RB.chosen(a,d,rec,e.tasks.memo)
        source=d.args[2].args[0];anchor=d.args[0];lift=source.args[0]
        with self.assertRaises(Invalid):RB.chosen(a,d,rec,{})
        with self.assertRaises(Invalid):GC.matches(a,d,C.return_task(a,lift,anchor),e.tasks.memo)
        with self.assertRaises(Invalid):A.observe(a,'return-descriptor',(lift,source),e.tasks.memo)
        with self.assertRaises(Invalid):A.observe(a,'return-descriptor',(anchor,source),{})
        other=C.task(a,anchor.args[0],C.context(a,(Q.const(a,True),)))
        with self.assertRaises(Invalid):A.observe(a,'return-descriptor',(other,source),e.tasks.memo)
        out=A.observe(a,'return-descriptor',(anchor,source),e.tasks.memo)
        self.assertIs(out.args[2],q)
        with self.assertRaises(Invalid):C.replay(a,e.m,anchor,out)
        self.assertNotIn(q,e.tasks.memo)

if __name__=='__main__':unittest.main(verbosity=2)
