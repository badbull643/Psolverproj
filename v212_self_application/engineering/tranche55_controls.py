"""Exposed CP55 controls. No supplied witnesses or construction recipes."""
import unittest
from tranche54_controls import WIDE,arena,bounded,finish,train,events
from tranche50_controls import resume
from psolve import occurrence_interfaces as OI,construction_learning as CL,scoped_proof as C
from psolve import cut_interfaces as CI,graph_interfaces as GI,terms as T
from psolve.program_kernel import Invalid
CONFIG=dict(WIDE,occurrence_interfaces=True,occurrence_counts=True)

class OccurrenceControls(unittest.TestCase):
    def test_cold_then_cross_cardinality_and_resume(self):
        a,m=arena();empty=CL.empty(a)
        z=bounded(a,m,empty,0,100,lambda x:x+x==74,CONFIG)
        finish(z);self.assertEqual(z.status,'certificate_candidate')
        receipt=a.unpack(events(z,'occurrence_used')[0]['receipt'])
        self.assertIs(OI.execute(a,m,empty,receipt),z.certificate)
        self.assertEqual(len(receipt.args[1].args[1].args[0].args[2].args),2)
        cat=train(z);self.assertEqual(len(cat.args[1].args),1)
        self.assertEqual(cat.args[1].args[0].op,'definition/choice-origin-occurrence')
        CL.verify_catalogue(a,m,cat,64);resume(z)
        y=bounded(a,m,cat,0,100,lambda x:165==(x+x)+x,CONFIG)
        self.assertFalse(CI.plans(a,m,y.root_task,cat,True).args)
        self.assertFalse(GI.plans(a,m,y.root_task,cat).args)
        for _ in range(10):y.expand()
        j=next(j for j in y.agenda.jobs.values() if j.lane=='occurrence-search')
        self.assertGreater(j.state.args[5].atom,0)
        other=resume(y);offset=len(y.events)
        while y.status=='searching':y.expand();other.expand()
        self.assertEqual(y.status,'certificate_candidate')
        self.assertEqual(y.events[offset:],other.events)
        self.assertEqual(y.snapshot(),other.snapshot());self.assertEqual(m.count,other.m.count)
        r=a.unpack(events(y,'occurrence_used')[0]['receipt'])
        self.assertIs(r.args[3].args[2],cat.args[1].args[0])
        self.assertEqual(len(r.args[1].args[1].args[0].args[2].args),3)
        self.assertTrue(C.replay(a,m,y.root_task,y.certificate))
        train(y);resume(y)

    def test_shared_identity_and_count_ablation(self):
        a,m=arena();empty=CL.empty(a)
        z=bounded(a,m,empty,0,100,lambda x:(x+5)+(x+9)==108,CONFIG)
        cat=train(z)
        y=bounded(a,m,cat,0,100,lambda x:(x+7)+(x+7)==112,CONFIG)
        f=OI.frontier(a,m,y.root_task,True)
        groups=f.args[1].args
        self.assertEqual([len(r.args[2].args) for r in groups],[2,2])
        self.assertEqual(len(f.args[2].args),5)
        off=OI.frontier(a,m,y.root_task,False)
        self.assertEqual(len(off.args[2].args),3)
        self.assertEqual(f.args[1],off.args[1])
        finish(y);self.assertTrue(events(y,'occurrence_used'))
        r=a.unpack(events(y,'occurrence_used')[0]['receipt'])
        self.assertIs(r.args[3].args[2],cat.args[1].args[0])
        self.assertTrue(C.replay(a,m,y.root_task,y.certificate))
        train(y);CL.verify_catalogue(a,m,y.choices.catalogue(),64);resume(y)
        with self.assertRaises(Invalid):CL.check_occurrence_mode(cat.args[1].args,True,False)

    def test_refusal_scope_count_and_checkpoint_tamper(self):
        a,m=arena();empty=CL.empty(a)
        z=bounded(a,m,empty,0,100,lambda x:x+x==74,CONFIG);cat=train(z)
        y=bounded(a,m,cat,0,10,lambda x:x+x+x==165,CONFIG)
        sp=OI.space(a,m,y.root_task,cat,True);s=OI.initial(a,sp)
        for _ in range(12):
            kind,s,obs=OI.advance(a,m,s)
        OI.validate(a,m,y.root_task,cat,s,True)
        changed=a.call(s.op,*s.args[:5],a.atom(s.args[5].atom+1),s.args[6])
        with self.assertRaises(Invalid):OI.validate(a,m,y.root_task,cat,changed,True)
        for _ in range(300):
            kind,s,obs=OI.advance(a,m,s)
            self.assertNotEqual(kind,'checked')
            if kind=='exhausted':break
        self.assertEqual(kind,'exhausted')
        with self.assertRaises(Invalid):OI.resolve_count(a,m,y.root_task.args[0],a.datum((3,)))
        scoped=C.task(a,y.root_task.args[0],C.context(a,(a.call('term/const',a.atom(True)),)))
        self.assertIsNone(OI.space(a,m,scoped,cat,True))
        old=a.unpack(events(z,'occurrence_used')[0]['receipt'])
        bad=a.call(old.op,old.args[0],a.call(old.args[1].op,*old.args[1].args[:3],a.atom(False)),*old.args[2:])
        with self.assertRaises(Invalid):OI.execute(a,m,empty,bad)
        x=T.var('x');q=C.task(a,a.term(T.exists(x,T.integers(None,None),T.exists(T.var('y'),T.integers(None,None),x+x==74))))
        self.assertIsNone(OI.space(a,m,q,cat,True))

if __name__=='__main__':unittest.main()
