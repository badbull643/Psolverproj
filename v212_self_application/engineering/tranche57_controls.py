"""Exposed controls for CP57 typed incidence synthesis."""
import unittest
from unittest.mock import patch
from tranche56_controls import BATCH,used
from tranche54_controls import arena,bounded,finish,train,events
from tranche50_controls import resume
from psolve import construction_learning as CL, occurrence_interfaces as OI
from psolve import hypergraph_interfaces as HI, hypergraph_programs as GP, scoped_proof as C
from psolve.program_kernel import Invalid

PROGRAM=dict(BATCH,hypergraph_programs=True,hypergraph_proof_reuse=False)
INTERFACE=dict(PROGRAM,hypergraph_proof_reuse=True)
def repeat(x,n):
    y=x
    for _ in range(n-1):y=y+x
    return y
def first(x):return repeat(x,5)==repeat(x,2)+123
def second(x):return repeat(x,6)+8==repeat(x,2)+196
def target(x):return repeat(x,7)==repeat(x,3)+212
def program(a,r):
    return next(p for p in OI.leaves(a,r.args[3].args[0]) if p.op=='choice/hyper-program')

class HypergraphProgramControls(unittest.TestCase):
    def test_compound_without_legacy_templates_and_resume(self):
        a,m=arena()
        with patch.object(OI,'frontier',side_effect=AssertionError('old adapter')),patch.object(OI,'resolve_count',side_effect=AssertionError('count')),patch.object(HI,'frontier',side_effect=AssertionError('old measurements')),patch.object(HI,'admitted',side_effect=AssertionError('templates')),patch.object(HI,'measure',side_effect=AssertionError('old measurement')),patch.object(HI,'resolve',side_effect=AssertionError('old resolution')):
            z=bounded(a,m,CL.empty(a),0,100,first,PROGRAM);cat=train(z)
            r=used(z);p=program(a,r)
            self.assertEqual(p.args[0].op,'gp/scalar')
            self.assertTrue(all(q.op=='gp/fold' and q.args[1].op=='gp/set' for q in p.args[0].args[1:]))
            self.assertTrue(C.replay(a,m,z.root_task,z.certificate));resume(z)
            y=bounded(a,m,cat,0,100,target,PROGRAM)
            for _ in range(7):y.expand()
            other=resume(y);off=len(y.events)
            while y.status=='searching':y.expand();other.expand()
            self.assertEqual(y.status,'certificate_candidate')
            self.assertEqual(y.events[off:],other.events);self.assertEqual(y.snapshot(),other.snapshot())
            self.assertEqual(m.count,other.m.count)
            ry=used(y);self.assertIs(program(a,ry),p)
            self.assertIs(ry.args[3].args[2],cat.args[1].args[0])
            self.assertIsNot(GP.resolve(a,m,z.root_task.args[0],p),GP.resolve(a,m,y.root_task.args[0],p))
            self.assertTrue(C.replay(a,m,y.root_task,y.certificate))

    def test_independent_program_lineage_and_checked_proof_interface(self):
        a,m=arena();z=bounded(a,m,CL.empty(a),0,100,first,INTERFACE);cat=train(z)
        y=bounded(a,m,cat,0,100,second,INTERFACE);finish(y)
        self.assertEqual(y.status,'certificate_candidate');ry=used(y);f=ry.args[1]
        self.assertIs(ry.args[3].args[2],a.atom(None))
        self.assertIs(ry.args[3].args[3].args[0].args[1],cat.args[1].args[0])
        self.assertIs(program(a,ry),program(a,used(z)))
        self.assertIs(GP.interfaces(a,m,cat),f.args[8])
        hits=[]
        for v in events(y,'occurrence_step'):
            o=a.unpack(v['observation'])
            if o.op=='hyper/admitted' and len(o.args)==6:
                x=o.args[5];self.assertIn(x,f.args[8].args)
                self.assertGreaterEqual(len(x.args[2].args),2);self.assertGreater(x.args[3].atom,0)
                self.assertIn((o.args[0],x),GP.proof_requests(a,m,f,o.args[0].args[0]))
                for q,rule,pl,ns in (e.args for e in o.args[2].args):
                    self.assertEqual(C.checked_premises(a,m,q,rule.atom,pl.args),ns.args)
                hits.append(x)
        self.assertTrue(hits);self.assertTrue(C.replay(a,m,y.root_task,y.certificate))
        train(y);resume(y)

    def test_mode_tamper_and_negative_bound(self):
        a,m=arena();z=bounded(a,m,CL.empty(a),0,100,first,PROGRAM);cat=train(z)
        r=used(z);f=r.args[1];hg=f.args[4]
        with self.assertRaises(Invalid):CL.check_occurrence_mode(cat.args[1].args,True,False,True,True)
        with self.assertRaises(Invalid):CL.check_occurrence_mode(cat.args[1].args,True,False,True,True,True,True)
        p=GP.wrap(a,GP.fold(a,a.symbol('term/add'),a.call('gp/reach',a.datum((99,)))))
        with self.assertRaises(Invalid):GP.measure(a,m,hg,p)
        badgraph=a.call(hg.op,*hg.args[:2],a.seq(*hg.args[2].args[1:]))
        badf=a.call(f.op,*f.args[:4],badgraph,*f.args[5:])
        with self.assertRaises(Invalid):OI.execute(a,m,CL.empty(a),a.call(r.op,r.args[0],badf,*r.args[2:]))
        y=bounded(a,m,cat,0,10,first,PROGRAM)
        sp=OI.space(a,m,y.root_task,cat,False,True,True,True,False);s=OI.initial(a,sp)
        for _ in range(8):
            k,s,_=OI.advance(a,m,s);self.assertNotEqual(k,'checked')
        OI.validate(a,m,y.root_task,cat,s,False,True,True,True,False)
        bad=a.call(s.op,*s.args[:3],a.atom(s.args[3].atom+1))
        with self.assertRaises(Invalid):OI.validate(a,m,y.root_task,cat,bad,False,True,True,True,False)

if __name__=='__main__':unittest.main()
