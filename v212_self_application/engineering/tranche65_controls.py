"""Exposed controls; none are the externally selected CP65 panel."""
import unittest
from tranche62_controls import PARAM
from tranche53_controls import bounded,finish
from tranche2_controls import arena
from tranche54_controls import train,events
from tranche50_controls import resume
from psolve import construction_learning as CL,occurrence_interfaces as OI,structural_views as SV,hypergraph_interfaces as HI,scoped_proof as C
from psolve.program_kernel import Invalid
CFG=dict(PARAM,parameterized_proof_composition=True,structural_views=True,learned_views=True)
def used(z):return z.a.unpack(events(z,'occurrence_used')[0]['receipt'])
class StructuralViewControls(unittest.TestCase):
    def test_relocated_view_new_arithmetic_and_replay(self):
        a,m=arena();cat=CL.empty(a)
        z=bounded(a,m,cat,0,100,lambda x:x+11==54,CFG);finish(z,4000)
        r=used(z);self.assertTrue(OI.is_view(r.args[1]));self.assertIs(OI.execute(a,m,cat,r),z.certificate)
        cat=train(z);rows=SV.acquired(a,m,cat);self.assertEqual(len(rows),1)
        d,owner,ss=rows[0].args
        self.assertEqual(d.args[1].op,'sv/pick')
        v=bounded(a,m,cat,0,100,lambda x:42/x==7,CFG)
        for _ in range(12):
            if v.status!='searching':break
            v.expand()
        resume(v);finish(v,4000)
        rv=used(v);self.assertTrue(OI.is_view(rv.args[1]));code=rv.args[3].args[0];ls=OI.leaves(a,code)
        self.assertEqual(rv.args[3].args[-1].args,(rows[0],))
        self.assertTrue(all(x.args[0] is d for x in ls))
        self.assertNotEqual(tuple(x.args[2] for x in ss.args),tuple(x.args[2] for x in ls))
        self.assertNotEqual(OI.decompose(a,r.args[3].args[0])[0],OI.decompose(a,code)[0])
        self.assertIs(OI.execute(a,m,cat,rv),v.certificate);self.assertTrue(C.replay(a,m,v.root_task,v.certificate))
        train(v);CL.verify_catalogue(a,m,v.choices.catalogue(),64);resume(v)
    def test_singleton_admission_and_learning_ablation(self):
        a,m=arena();cat=CL.empty(a);z=bounded(a,m,cat,0,100,lambda x:x+11==54,CFG)
        with self.assertRaises(Invalid):HI.graph(a,m,z.root_task)
        g=HI.graph(a,m,z.root_task,True)
        self.assertEqual(g.op,'sv/graph')
        self.assertTrue(any(e.args[0].atom=='identity' and len(e.args[2].args)==1 for e in g.args[2].args))
        finish(z,4000);cat=train(z)
        t=bounded(a,m,CL.empty(a),0,100,lambda x:42/x==7,CFG).root_task
        sp=SV.space(a,m,t,cat,False,False)
        self.assertFalse(sp.args[1].args[10].args[6].args[1].args)
        self.assertTrue(all(not r.args[-1].args for r in sp.args[2].args))
        self.assertTrue(all(b.args[0].args[1].op!='sv/pick' for b in sp.args[1].args[10].args[6].args[2].args))
        with self.assertRaises(Invalid):CL.check_occurrence_mode(z.choices.entries,True,False,True,True,True,False,True,False,True,False,True,True,True,True,False,False)
    def test_tamper_path_contract_and_negative(self):
        a,m=arena();cat=CL.empty(a)
        z=bounded(a,m,cat,0,100,lambda x:x+11==54,CFG);finish(z,4000);r=used(z)
        p=OI.leaves(a,r.args[3].args[0])[0];d,i,path=p.args
        with self.assertRaises(Invalid):SV.resolve(a,m,z.root_task.args[0],a.call(p.op,d,i,a.datum((1,))))
        with self.assertRaises(Invalid):SV.resolve(a,m,z.root_task.args[0],a.call(p.op,a.call(d.op,a.symbol('sv:forged'),d.args[1]),i,path))
        cat=train(z)
        neg=bounded(a,m,cat,0,3,lambda x:42/x==7,CFG);finish(neg,4000)
        self.assertNotEqual(neg.status,'certificate_candidate')
if __name__=='__main__':unittest.main()
