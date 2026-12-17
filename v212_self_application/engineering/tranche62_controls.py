"""Exposed G1 controls for parameterized interfaces (not the frozen panel)."""
import unittest
from tranche61_controls import sources,COMPOSE
from tranche57_controls import repeat,used,program
from tranche54_controls import bounded,finish,train
from tranche50_controls import resume
from psolve import parameterized_interfaces as PI,hypergraph_programs as GP
from psolve import hypergraph_economics as EC,hypergraph_composition as GC
from psolve import occurrence_interfaces as OI,scoped_proof as C,construction_learning as CL
from psolve.program_kernel import Invalid

PARAM=dict(COMPOSE,parameterized_interfaces=True)
def nested(x):return repeat(x,7)-repeat(x,2)==215
def later(x):return 126==repeat(x,6)-repeat(x,3)

class ParameterControls(unittest.TestCase):
    def test_recurrent_checked_owners_and_moved_consumption(self):
        a,m,cat=sources(PARAM)
        rows=PI.acquire(a,m,cat)
        self.assertEqual(len(rows),5)
        for d,examples,price in (r.args for r in rows):
            self.assertEqual(len({e.args[0] for e in examples.args}),2)
            self.assertGreater(price.atom,0)
            self.assertEqual(a.value(d.args[4]),tuple(sorted(set.intersection(*(set(a.value(e.args[4])) for e in examples.args)))))
        v=bounded(a,m,cat,0,100,nested,PARAM);finish(v,4000)
        self.assertEqual(v.status,'certificate_candidate')
        rec=used(v);f=rec.args[1];self.assertTrue(OI.parameterized_mode(f));self.assertEqual(f.args[10].args[0].atom,1)
        p=program(a,rec).args[0];self.assertEqual(p.op,'gp/bind')
        d,ss,body=p.args;source=next(q for q in rows if q.args[0] is d)
        self.assertNotIn(ss.args,{e.args[3].args for e in source.args[1].args})
        self.assertGreater(len(ss.args[1].args[0].args),2)
        self.assertIs(PI.materialize(a,m,p)[0],body)
        self.assertIs(OI.execute(a,m,cat,rec),v.certificate)
        self.assertTrue(C.replay(a,m,v.root_task,v.certificate));resume(v)
        new=train(v);CL.verify_catalogue(a,m,new,64)
        new_rows=PI.acquire(a,m,new)
        self.assertTrue(any(len(r.args[1].args)>=3 and r.args[0] is d for r in new_rows))
        w=bounded(a,m,new,0,100,later,PARAM);finish(w,4000)
        self.assertEqual(w.status,'certificate_candidate');self.assertTrue(C.replay(a,m,w.root_task,w.certificate))

    def test_contract_and_target_fact_tampering_rejected(self):
        a,m,cat=sources(PARAM);v=bounded(a,m,cat,0,100,nested,PARAM)
        sp=EC.stage_space(a,m,v.root_task,cat,1,False,True,True,True);f=sp.args[1];hg=f.args[4]
        p=next(r.args[0].args[0] for r in f.args[6].args if r.args[0].args[0].op=='gp/bind')
        d,ss,body=p.args
        bad=a.call('pi/definition',a.symbol('pi:foreign'),*d.args[1:])
        with self.assertRaises(Invalid):GP.measure(a,m,hg,GP.wrap(a,a.call('gp/bind',bad,ss,body)))
        with self.assertRaises(Invalid):GP.measure(a,m,hg,GP.wrap(a,a.call('gp/bind',d,ss,ss.args[0])))
        # A root-left region contains all identity occurrences, violating the
        # learned strict overlap relationship even with exact substitution.
        foreign=PI.instantiate(a,m,d,(ss.args[0],a.call('gp/reach',a.datum((3,1)))))
        with self.assertRaises(Invalid):GP.measure(a,m,hg,GP.wrap(a,foreign))
        finish(v,4000);rec=used(v);f=rec.args[1];s=f.args[10]
        forged=a.call(f.op,*f.args[:10],a.call(s.op,*s.args[:4],a.call('pi/stage',s.args[4].args[0],a.seq())))
        with self.assertRaises(Invalid):OI.execute(a,m,cat,a.call(rec.op,rec.args[0],forged,*rec.args[2:]))

    def test_competing_compositions_and_negative_bound(self):
        a,m,cat=sources(PARAM);v=bounded(a,m,cat,0,10,nested,PARAM)
        sp=EC.stage_space(a,m,v.root_task,cat,1,False,True,True,True);f=sp.args[1]
        composite=[r for r in f.args[6].args if r.args[0].args[0].op=='gp/invoke']
        self.assertTrue(composite)
        for rec in composite:
            self.assertTrue(any(q.op=='gp/bind' for q in GC.nodes(rec.args[0].args[0])))
            self.assertIs(GP.measure(a,m,f.args[4],rec.args[0]),rec)
        finish(v,4000);self.assertNotEqual(v.status,'certificate_candidate')

if __name__=='__main__':unittest.main()
