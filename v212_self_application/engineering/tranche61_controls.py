"""CP61 exposed tests: named composition, promotion, progress purchases."""
import unittest
from unittest.mock import patch
from tranche60_controls import CAP
from tranche57_controls import first,second,repeat,used,program
from tranche54_controls import arena,bounded,finish,train,events
from tranche50_controls import resume
from psolve import construction_learning as CL,occurrence_interfaces as OI
from psolve import hypergraph_programs as GP,hypergraph_economics as EC,hypergraph_capabilities as HC
from psolve import capability_composition as CC,global_purchases as P,scoped_proof as C
from psolve.program_kernel import Invalid

COMPOSE=dict(CAP,capability_composition=True)
PROGRESS=dict(COMPOSE,proof_progress_purchases=True)
def mixed(x):return repeat(x,5)==480-repeat(x,3)
def later(x):return repeat(x,6)==420-repeat(x,4)

def sources(cfg):
    a,m=arena();z=bounded(a,m,CL.empty(a),0,100,first,cfg);cat=train(z)
    y=bounded(a,m,cat,0,100,second,cfg);cat=train(y)
    return a,m,cat

class CompositionControls(unittest.TestCase):
    def test_higher_order_named_composition_and_promotion(self):
        a,m,cat=sources(COMPOSE);rows,profiles=CC.selection(a,m,cat)
        self.assertEqual(len(rows),4);initial={x.args[0] for x in rows}
        with patch.object(GP,'programs',side_effect=AssertionError('old templates')):
            v=bounded(a,m,cat,0,100,mixed,COMPOSE);finish(v,4000)
            self.assertEqual(v.status,'certificate_candidate');r=used(v);p=program(a,r);front=r.args[1]
            self.assertEqual(front.args[10].args[0].atom,1);self.assertTrue(OI.capability_composition_mode(front))
            outer=p.args[0].args[0];self.assertEqual(p.args[0].op,'gp/invoke');self.assertNotIn(outer,initial)
            body,kind=HC.inspect(a,m,outer);self.assertEqual(kind,'numeric')
            self.assertEqual(len(CC.calls(body)),2);self.assertTrue(set(CC.calls(body))<=initial)
            self.assertTrue(any(x.args[0] is outer and x.args[1].atom=='offered' for x in front.args[10].args[3].args[1].args))
            self.assertIs(OI.execute(a,m,cat,r),v.certificate);self.assertTrue(C.replay(a,m,v.root_task,v.certificate))
            # No new name enters inherited acquisition until exact checked use.
            self.assertNotIn(outer,{x.args[0] for x in CC.selection(a,m,cat)[0]})
            cat=train(v);new,profiles=CC.selection(a,m,cat)
            self.assertIn(outer,{x.args[0] for x in new})
            evidence=next(x for x in profiles if x.args[0] is outer)
            self.assertEqual(evidence.args[3].atom,1);self.assertTrue(evidence.args[-1].atom)
            w=bounded(a,m,cat,0,100,later,COMPOSE);finish(w,4000)
            self.assertEqual(w.status,'certificate_candidate');rw=used(w)
            self.assertEqual(rw.args[1].args[10].args[0].atom,0);self.assertIs(program(a,rw),p)
            self.assertTrue(C.replay(a,m,w.root_task,w.certificate));resume(w)

    def test_composition_exact_binding_refusal_and_nested_tamper(self):
        a,m,cat=sources(COMPOSE);v=bounded(a,m,cat,0,100,lambda x:repeat(x,3)==171,COMPOSE)
        sp=EC.stage_space(a,m,v.root_task,cat,1,False,True,True)
        self.assertIsNotNone(sp);trials=sp.args[1].args[10].args[3].args[1].args
        self.assertTrue(any(x.args[1].atom=='binding-refused' and x.args[2].atom>0 for x in trials))
        for d,status,price,rec in (x.args for x in trials):
            body,kind=HC.inspect(a,m,d);self.assertTrue(CC.calls(body))
            if status.atom in ('offered','same-target-result'):
                self.assertIs(GP.measure(a,m,sp.args[1].args[4],rec.args[0]),rec)
        # Change an inner name: cannot create a new valid outer contract.
        d=next(x.args[0] for x in trials if x.args[0].args[1].op=='gp/scalar')
        body=d.args[1];h,l,r=body.args;inner=l.args[0]
        bad=a.call(inner.op,a.symbol('hc:foreign'),*inner.args[1:])
        with self.assertRaises(Invalid):HC.definition(a,m,GP.combine(a,h,a.call('gp/invoke',bad),r))
        z=bounded(a,m,cat,0,100,mixed,COMPOSE);finish(z,4000);rec=used(z);f=rec.args[1]
        s=f.args[10];bad=a.call(f.op,*f.args[:10],a.call(s.op,*s.args[:3],a.call('hc/stage',s.args[3].args[0],a.seq())))
        with self.assertRaises(Invalid):OI.execute(a,m,cat,a.call(rec.op,rec.args[0],bad,*rec.args[2:]))

    def test_progress_purchases_exact_resume(self):
        a,m,cat=sources(PROGRESS);v=bounded(a,m,cat,0,100,mixed,PROGRESS)
        for _ in range(300):v.expand()
        other=resume(v);off=len(v.events)
        while v.status=='searching':v.expand();other.expand()
        self.assertEqual(v.status,'certificate_candidate')
        self.assertEqual(v.events[off:],other.events);self.assertEqual(v.snapshot(),other.snapshot());self.assertEqual(m.count,other.m.count)
        o=P.ProgressObservations()
        for e in events(v,'worklet_slice'):
            f=e['purchase_family'];d=e['delta'];c=e['purchase_payoff'];progress=e['purchase_root_progress']
            self.assertEqual(sum(progress),c);self.assertTrue(all(x in (0,1) for x in progress))
            self.assertEqual(o.quote(f,d),e['purchase_increment']);self.assertLessEqual(e['purchase_increment'],max(1,d))
            self.assertEqual(e['purchase_floor'],0);o.add(f,d,c)
        self.assertEqual(o.rows,v.agenda.purchases.rows)
        self.assertTrue(any(e['purchase_payoff'] for e in events(v,'worklet_slice')))
        self.assertTrue(C.replay(a,m,v.root_task,v.certificate))

    def test_no_credit_for_internal_volume(self):
        a,m=arena();o=P.ProgressObservations()
        for _ in range(5):o.add('structure-0',100,1);o.add('ordinary',10,0)
        self.assertEqual(o.quote('structure-0',100),88);self.assertEqual(o.quote('ordinary',100),100)
        self.assertEqual(P.ProgressObservations.restore(a,o.wire(a)).rows,o.rows)
        with self.assertRaises(Invalid):P.Observations.restore(a,o.wire(a))

if __name__=='__main__':unittest.main()
