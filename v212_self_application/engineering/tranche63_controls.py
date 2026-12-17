"""Exposed G1 controls of proof-construction composition; not frozen missions."""
import unittest
from tranche61_controls import sources
from tranche62_controls import PARAM
from tranche57_controls import repeat,used
from tranche54_controls import bounded,finish,train,events
from tranche50_controls import resume
from psolve import occurrence_interfaces as OI,proof_composition as PC, hypergraph_economics as EC
from psolve import construction_learning as CL,scoped_proof as C,terms as T
from psolve.program_kernel import Invalid
CFG=dict(PARAM,parameterized_proof_composition=True)
def nested(x):return repeat(x,7)-repeat(x,2)+4==219
def reversed_nested(x):return 179==7+(repeat(x,6)-repeat(x,2))
def complex_nested(x):return repeat(x,6)-repeat(x,2)+(T.Node('const',3)+T.Node('const',5))==180

class ProofCompositionControls(unittest.TestCase):
    def test_checked_composition_promotion_and_relocation(self):
        a,m,cat=sources(CFG)
        z=bounded(a,m,cat,0,100,nested,CFG);finish(z,4000)
        self.assertEqual(z.status,'certificate_candidate');r=used(z);p=r.args[3].args[0]
        self.assertEqual(p.op,'choice/pcall');self.assertTrue(OI.proof_composition_mode(r.args[1]))
        d=p.args[0];rows,calls=r.args[1].args[10].args[5].args
        row=next(x for x in rows.args if x.args[0] is d)
        self.assertEqual(row.args[3].atom,0);self.assertIn(p,calls.args)
        # Both original root premises have actual checked returns.
        for owner,ss,needs,children,price,promoted in (e.args for e in row.args[1].args):
            self.assertGreater(price.atom,0);self.assertFalse(promoted.atom)
            self.assertTrue(all(C.replay(a,m,q,c) for q,c in zip(needs.args,children.args)))
        self.assertIs(OI.execute(a,m,cat,r),z.certificate);resume(z)
        cat=train(z);CL.verify_catalogue(a,m,cat,64)
        w=bounded(a,m,cat,0,100,reversed_nested,CFG);finish(w,4000)
        self.assertEqual(w.status,'certificate_candidate');rw=used(w);np=rw.args[3].args[0]
        self.assertEqual(np.op,'choice/pcall');self.assertIs(np.args[0],d);self.assertIsNot(np.args[1],p.args[1])
        self.assertNotEqual(np.args[1].args[-1].args[0].args[1],p.args[1].args[-1].args[0].args[1])
        promoted=next(x for x in rw.args[1].args[10].args[5].args[0].args if x.args[0] is d)
        self.assertGreaterEqual(promoted.args[3].atom,1)
        self.assertIs(OI.execute(a,m,cat,rw),w.certificate);resume(w)

    def test_maximal_closed_region_and_exact_restore(self):
        a,m,cat=sources(CFG);v=bounded(a,m,cat,0,100,complex_nested,CFG)
        finish(v,4000);self.assertEqual(v.status,'certificate_candidate');r=used(v);p=r.args[3].args[0]
        self.assertEqual(p.op,'choice/pcall')
        ports={x.args[0]:x.args[1] for x in r.args[1].args[2].args}
        self.assertTrue(any(q.op=='choice/project' and ports[q].op=='term/add' for q in p.args[1].args))
        self.assertIs(PC.check_target(a,m,v.root_task.args[0],p),p.args[2])
        self.assertIs(OI.execute(a,m,cat,r),v.certificate)
        # Check active continuation with PC proposals in the frontier.
        z=bounded(a,m,cat,0,100,nested,CFG)
        for _ in range(280):
            if z.status!='searching':break
            z.expand()
        resume(z)

    def test_tampering_unowned_and_negative(self):
        a,m,cat=sources(CFG);v=bounded(a,m,cat,0,10,nested,CFG)
        sp=EC.stage_space(a,m,v.root_task,cat,1,False,True,True,True,True)
        f=sp.args[1];p=f.args[10].args[5].args[1].args[0];d,ss,body=p.args
        with self.assertRaises(Invalid):PC.materialize(a,m,a.call(p.op,a.call(d.op,a.symbol('pc:foreign'),*d.args[1:]),ss,body))
        with self.assertRaises(Invalid):PC.materialize(a,m,a.call(p.op,d,ss,ss.args[0]))
        # A variable or binder is not a maximal closed numeric dependency.
        bad=PC.instantiate(a,m,d,(a.call('choice/project',a.datum((1,))),*ss.args[1:]))
        with self.assertRaises(Invalid):PC.check_target(a,m,v.root_task.args[0],bad)
        self.assertIsNone(EC.stage_space(a,m,v.root_task,CL.empty(a),1,False,True,True,True,True))
        finish(v,4000);self.assertNotEqual(v.status,'certificate_candidate')
        self.assertTrue(any('pcall' in str(e) for e in events(v,'occurrence_step')))

if __name__=='__main__':unittest.main()
