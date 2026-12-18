"""Exposed CP51 controls: no numerical answers or route supplied to cold work."""
import unittest
from unittest.mock import patch
from tranche2_controls import arena
from tranche42_controls import events
from tranche49_controls import episode,train
from tranche50_controls import CONFIG as OLD,resume
from psolve import construction_learning as CL, goal_construction as GD
from psolve import cold_runtime as CR, scoped_proof as C, durable_fragments as DF, proof_transfer as PT
from psolve import hypothesis_runtime as HR
from psolve.program_kernel import Invalid
from psolve.residual_unified import Stop

CONFIG=dict(OLD,cold_acquisition=True,cold_policy=True)

def finish(z):
    for _ in range(6000):
        if z.status!='searching':break
        z.expand()
    return z


class ColdControls(unittest.TestCase):
    def test_cold_actual_consumption_and_admission(self):
        a,m=arena()
        with patch.object(DF,'flow',side_effect=AssertionError('old structural matcher')),patch.object(PT,'peel',side_effect=AssertionError('old path matcher')):
            z=episode(a,m,CL.empty(a),lambda x:311==13*x+12,CONFIG)
            self.assertFalse(events(z,'proof_transfer_offered'))
            self.assertTrue(events(z,'cold_acquisition_offered'))
            finish(z);self.assertEqual(z.status,'certificate_candidate')
            self.assertTrue(events(z,'cold_rehearsal_refusal'))
            self.assertTrue(events(z,'cold_rehearsal_request-admitted'))
            self.assertTrue(events(z,'cold_candidate_handed_off'))
            self.assertEqual(len(events(z,'cold_premise_consumed')),2)
            self.assertEqual(len(events(z,'goal_construction_used')),1)
            u=a.unpack(events(z,'goal_construction_used')[0]['evidence'])
            t,_,p=GD.use_parts(a,m,u)
            self.assertIs(t,z.root_task);self.assertIs(p,z.certificate)
            for q in u.args[0].args[4].args[2].args:self.assertIn(q,z.tasks.memo)
            cat=train(z)
            self.assertEqual(len(z.choices.bundles),1)
            CL.verify_catalogue(a,m,cat,64)

    def test_order_ablation_and_exact_resumption(self):
        results=[]
        for learn in (True,False):
            a,m=arena();z=episode(a,m,CL.empty(a),lambda x:311==13*x+12,dict(CONFIG,cold_policy=learn))
            for _ in range(40):z.expand()
            j=next(j for j in z.agenda.jobs.values() if j.lane=='cold-search')
            self.assertTrue(j.state.args[2].args)
            other=resume(z);offset=len(z.events)
            while z.status=='searching':
                z.expand();other.expand()
            self.assertEqual(z.status,'certificate_candidate')
            self.assertEqual(z.events[offset:],other.events)
            self.assertEqual(m.paid,other.m.paid);self.assertEqual(m.count,other.m.count)
            self.assertEqual(z.snapshot(),other.snapshot())
            results.append((m.paid,z.expansions))
        self.assertLess(results[0][0],results[1][0])
        self.assertLess(results[0][1],results[1][1])

    def test_delivery_checkpoint_and_prefix_tamper(self):
        a,m=arena();z=episode(a,m,CL.empty(a),lambda x:x+17==51,CONFIG)
        for _ in range(1000):
            if any(j.lane=='cold-return' for j in z.agenda.jobs.values()):break
            z.expand()
        j=next(j for j in z.agenda.jobs.values() if j.lane=='cold-search')
        search,k=j.state.args;space=search.args[0]
        self.assertEqual(j.status,'waiting')
        self.assertIs(CR.validate(a,m,space,search,True),search.args[4])
        with self.assertRaises(Invalid):CR.validate(a,m,space,search,False)
        bad=a.call(search.op,*search.args[:2],a.seq(),*search.args[3:])
        with self.assertRaises(Invalid):CR.validate(a,m,space,bad,True)
        other=resume(z);offset=len(z.events)
        while z.status=='searching':
            z.expand();other.expand()
        self.assertEqual(z.status,'certificate_candidate')
        self.assertEqual(z.events[offset:],other.events);self.assertEqual(m.paid,other.m.paid)

    def test_exhaustion_is_not_certificate_and_stop_propagates(self):
        a,m=arena();z=episode(a,m,CL.empty(a),lambda x:3*x==10,CONFIG)
        space=z.goal_choices.demands[z.root_task];s=CR.initial(a,space)
        with patch.object(CR.Q,'local_prepare',side_effect=Stop('test budget')):
            _,s,_=CR.advance(a,m,s)
            with self.assertRaises(Stop):CR.advance(a,m,s)
        for _ in range(CR.MAX_SLICES+1):
            kind,s,_=CR.advance(a,m,s)
            if kind=='exhausted':break
            self.assertNotEqual(kind,'winner')
        self.assertEqual(kind,'exhausted')
        self.assertIsNone(z.certificate)

    def test_existing_transfer_competes_without_cold(self):
        a,m=arena();z=episode(a,m,CL.empty(a),lambda x:x+4==13,CONFIG);cat=train(z)
        z=episode(a,m,cat,lambda x:x+20==81,CONFIG)
        self.assertTrue(events(z,'proof_transfer_offered'))
        self.assertFalse(events(z,'cold_acquisition_offered'))
        finish(z);self.assertEqual(z.status,'certificate_candidate')
        self.assertTrue(events(z,'proof_transfer_used'))


if __name__=='__main__':unittest.main()
