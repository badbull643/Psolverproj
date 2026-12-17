"""Exposed controls: generic grammar, exact source subtrees, cost custody."""
import unittest
from unittest.mock import patch
from tranche57_controls import PROGRAM,first,second,target,used,program
from tranche54_controls import arena,bounded,finish,train,events
from tranche50_controls import resume
from psolve import construction_learning as CL, occurrence_interfaces as OI
from psolve import hypergraph_programs as GP,hypergraph_interfaces as HI,hypergraph_composition as GC,scoped_proof as C
from psolve.program_kernel import Invalid

CLOSURE=dict(PROGRAM,hypergraph_composition=True,hypergraph_subprogram_reuse=False)
LEARNED=dict(CLOSURE,hypergraph_subprogram_reuse=True)

class GenericCompositionControls(unittest.TestCase):
    def test_finds_nested_program_without_any_old_generator(self):
        a,m=arena();cat=CL.empty(a)
        with patch.object(GP,'programs',side_effect=AssertionError('old paired skeleton')),patch.object(HI,'frontier',side_effect=AssertionError('legacy frontier')),patch.object(HI,'measure',side_effect=AssertionError('legacy template')),patch.object(OI,'resolve_count',side_effect=AssertionError('legacy count')):
            z=bounded(a,m,cat,0,100,first,LEARNED);cat=train(z);r=used(z);f=r.args[1];p=program(a,r)
            self.assertTrue(OI.composition_mode(f));self.assertTrue(OI.subprogram_mode(f))
            self.assertEqual(p.args[0].op,'gp/scalar')
            self.assertGreaterEqual(sum(q.op=='gp/scalar' for q in GC.nodes(p.args[0])),2)
            self.assertTrue(any(q.op=='gp/set' for q in GC.nodes(p.args[0])))
            self.assertTrue(C.replay(a,m,z.root_task,z.certificate));resume(z)
            y=bounded(a,m,cat,0,100,target,LEARNED)
            for _ in range(7):y.expand()
            other=resume(y);off=len(y.events)
            while y.status=='searching':y.expand();other.expand()
            self.assertEqual(y.status,'certificate_candidate');self.assertEqual(y.events[off:],other.events)
            self.assertEqual(y.snapshot(),other.snapshot());self.assertEqual(m.count,other.m.count)
            self.assertIs(program(a,used(y)),p);self.assertIsNot(GP.resolve(a,m,z.root_task.args[0],p),GP.resolve(a,m,y.root_task.args[0],p))
            self.assertTrue(C.replay(a,m,y.root_task,y.certificate))

    def test_owned_subtrees_price_ablation_and_new_recipe(self):
        a,m=arena();z=bounded(a,m,CL.empty(a),0,100,first,LEARNED);cat=train(z)
        y=bounded(a,m,cat,0,100,second,LEARNED);finish(y);self.assertEqual(y.status,'certificate_candidate')
        r=used(y);f=r.args[1];trace=f.args[9]
        self.assertIs(r.args[3].args[2],a.atom(None));self.assertIs(r.args[3].args[3].args[0].args[1],cat.args[1].args[0])
        self.assertIs(program(a,r),program(a,used(z)))
        self.assertTrue(trace.args[0].args)
        self.assertEqual(trace.args[0].args,GC.learned(a,m,cat))
        old=set(GC.nodes(program(a,used(z)).args[0]))
        for rec in trace.args[0].args:
            self.assertIn(rec.args[0],old);self.assertEqual(rec.args[1].args,cat.args[1].args);self.assertGreater(rec.args[2].atom,0)
        stats={x.args[0].atom:x.args[1].atom for x in trace.args[1].args}
        self.assertGreater(stats['owned_bindings'],1);self.assertGreater(stats['evaluation_quote'],0)
        self.assertLessEqual(stats['pair_trials'],GC.PAIR_CAP)
        self.assertTrue(C.replay(a,m,y.root_task,y.certificate));train(y);resume(y)
        # Ablate subtrees on the same graph/catalogue, not whole program transfer.
        f2=GP.frontier(a,m,y.root_task,True,cat,False,True,False)
        self.assertTrue(OI.composition_mode(f2));self.assertFalse(OI.subprogram_mode(f2));self.assertFalse(f2.args[9].args[0].args)
        self.assertIn(program(a,used(z)),[rec.args[0] for rec in f2.args[6].args])

    def test_foreign_receipt_mode_and_trace_refused(self):
        a,m=arena();z=bounded(a,m,CL.empty(a),0,100,first,CLOSURE);cat=train(z);r=used(z);f=r.args[1]
        with self.assertRaises(Invalid):CL.check_occurrence_mode(cat.args[1].args,True,False,True,True,True,False,True,True)
        with self.assertRaises(Invalid):CL.check_occurrence_mode(cat.args[1].args,True,False,True,True,True,False)
        old=f.args[9];badtrace=a.call(old.op,*old.args[:1],a.seq(),*old.args[2:])
        badf=a.call(f.op,*f.args[:9],badtrace)
        with self.assertRaises(Invalid):OI.execute(a,m,CL.empty(a),a.call(r.op,r.args[0],badf,*r.args[2:]))
        y=bounded(a,m,cat,0,10,first,CLOSURE)
        sp=OI.space(a,m,y.root_task,cat,False,True,True,True,False,True,False);s=OI.initial(a,sp)
        for _ in range(10):
            k,s,_=OI.advance(a,m,s);self.assertNotEqual(k,'checked')
        OI.validate(a,m,y.root_task,cat,s,False,True,True,True,False,True,False)
        bad=a.call(s.op,*s.args[:3],a.atom(s.args[3].atom+1))
        with self.assertRaises(Invalid):OI.validate(a,m,y.root_task,cat,bad,False,True,True,True,False,True,False)

if __name__=='__main__':unittest.main()
