"""Exposed controls for CP60 executable structural acquisitions."""
import unittest
from unittest.mock import patch
from tranche59_controls import WIDEN
from tranche57_controls import first,second,target,repeat,used,program
from tranche54_controls import arena,bounded,finish,train,events
from tranche50_controls import resume
from psolve import construction_learning as CL, occurrence_interfaces as OI
from psolve import hypergraph_programs as GP,hypergraph_capabilities as HC,hypergraph_economics as EC,scoped_proof as C
from psolve import global_purchases as P
from psolve.program_kernel import Invalid

CAP=dict(WIDEN,hypergraph_capabilities=True)
GLOBAL=dict(CAP,global_purchases=True)

class CapabilityControls(unittest.TestCase):
    def test_named_independent_use_and_tamper(self):
        a,m=arena()
        with patch.object(GP,'programs',side_effect=AssertionError('legacy grammar')):
            z=bounded(a,m,CL.empty(a),0,100,first,CAP);cat=train(z)
            self.assertFalse(HC.acquire(a,m,cat))
            y=bounded(a,m,cat,0,100,second,CAP);cat=train(y)
            rows=HC.acquire(a,m,cat);self.assertEqual(len(rows),4)
            self.assertEqual(sum(r.args[0].args[2].atom=='numeric' for r in rows),2)
            self.assertTrue(all(len(set(r.args[1].args))==2 for r in rows))
            v=bounded(a,m,cat,0,100,lambda x:repeat(x,3)==171,CAP);finish(v)
            r=used(v);p=program(a,r);self.assertEqual(p.args[0].op,'gp/invoke')
            self.assertIsNot(p,program(a,used(y)));self.assertEqual(r.args[1].args[10].args[0].atom,0)
            self.assertIn(p.args[0].args[0],tuple(x.args[0] for x in rows))
            self.assertTrue(C.replay(a,m,v.root_task,v.certificate))
            self.assertIs(OI.execute(a,m,cat,r),v.certificate)
            d=p.args[0].args[0];bad=a.call(d.op,a.symbol('hc:wrong'),*d.args[1:])
            with self.assertRaises(Invalid):GP.measure(a,m,r.args[1].args[4],GP.wrap(a,a.call('gp/invoke',bad)))
            bad=a.call(d.op,*d.args[:2],a.symbol('set'),d.args[3])
            with self.assertRaises(Invalid):HC.inspect(a,m,bad)
            f=r.args[1];badf=a.call(f.op,*f.args[:10],a.call('ec/stage',*f.args[10].args[:2],a.seq()))
            with self.assertRaises(Invalid):OI.execute(a,m,cat,a.call(r.op,r.args[0],badf,*r.args[2:]))
            with self.assertRaises(Invalid):CL.check_occurrence_mode(cat.args[1].args,True,False,True,True,True,False,True,False,True,False)
            train(v);resume(v)

    def test_global_exact_resume_and_actual_observations(self):
        a,m=arena();z=bounded(a,m,CL.empty(a),0,100,first,GLOBAL);cat=train(z)
        y=bounded(a,m,cat,0,100,second,GLOBAL);cat=train(y)
        v=bounded(a,m,cat,0,100,lambda x:repeat(x,3)==171,GLOBAL)
        for _ in range(15):v.expand()
        o=resume(v);off=len(v.events)
        while v.status=='searching':v.expand();o.expand()
        self.assertEqual(v.status,'certificate_candidate');self.assertEqual(v.events[off:],o.events)
        self.assertEqual(v.snapshot(),o.snapshot());self.assertEqual(m.count,o.m.count)
        obs=P.Observations()
        for e in events(v,'worklet_slice'):
            f=e['purchase_family'];d=e['delta'];c=e['purchase_payoff']
            self.assertEqual(obs.quote(f,d),e['purchase_increment']);obs.add(f,d,c)
            self.assertEqual(e['purchase_after'],max(e['purchase_before']+e['purchase_increment'],e['purchase_floor']))
        self.assertEqual(obs.rows,v.agenda.purchases.rows)
        self.assertGreater(sum(c for rows in obs.rows.values() for _,c in rows),0)
        self.assertTrue(C.replay(a,m,v.root_task,v.certificate))

    def test_quote_competition_and_bound(self):
        a,m=arena();o=P.Observations()
        for _ in range(4):
            o.add('ordinary',100,1);o.add('structure-0',100,0)
        self.assertEqual(o.quote('structure-0',100),200)
        self.assertEqual(o.quote('ordinary',100),50)
        for _ in range(20):o.add('ordinary',50,0)
        self.assertEqual(len(o.rows['ordinary']),P.WINDOW)
        self.assertEqual(P.Observations.restore(a,o.wire(a)).rows,o.rows)

if __name__=='__main__':unittest.main()
