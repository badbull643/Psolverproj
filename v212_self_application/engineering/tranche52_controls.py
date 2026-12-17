"""Exposed CP52 engineering controls for actual checked composition."""
import unittest
from unittest.mock import patch
from tranche2_controls import arena
from tranche42_controls import events
from tranche49_controls import episode
from tranche50_controls import resume
from tranche51_controls import CONFIG as OLD
from psolve import cold_composition as CC, goal_construction as GD, cold_runtime as CR
from psolve import construction_learning as CL,scoped_proof as C,durable_fragments as DF,proof_transfer as PT
from psolve.program_kernel import Invalid
from psolve.residual_unified import Stop

CONFIG=dict(OLD,cold_composition=True,cold_purchase=True)


def deeper(a,m,config=CONFIG):
    return episode(a,m,CL.empty(a),lambda x:31*((x+9)*13)==25792,config)


class CompositionColdControls(unittest.TestCase):
    def test_actual_four_leaf_consumer_and_resume(self):
        a,m=arena();z=deeper(a,m)
        with patch.object(DF,'flow',side_effect=AssertionError('old adapter')),patch.object(PT,'peel',side_effect=AssertionError('old matcher')):
            # Restore in a genuinely launched compositional batch.
            for _ in range(120):z.expand()
            j=next(j for j in z.agenda.jobs.values() if j.lane=='cold-search')
            self.assertEqual(j.state.op,'worklet/cold-composed')
            self.assertGreater(j.state.args[4].atom,0)
            other=resume(z);offset=len(z.events)
            for _ in range(100):z.expand();other.expand()
            self.assertEqual(z.events[offset:],other.events)
            self.assertEqual(m.paid,other.m.paid);self.assertEqual(m.count,other.m.count)
            self.assertEqual(z.snapshot(),other.snapshot())
            # Checked return is still a real TaskRuntime dependency.
            for _ in range(6000):
                if any(j.lane=='cold-return' for j in z.agenda.jobs.values()):break
                if z.status!='searching':break
                z.expand()
            self.assertTrue(any(j.lane=='cold-return' for j in z.agenda.jobs.values()))
            self.assertIn(z.root_task,z.goal_choices.widened)
            other=resume(z);offset=len(z.events)
            while z.status=='searching':z.expand();other.expand()
            self.assertEqual(z.status,'certificate_candidate')
            self.assertEqual(z.events[offset:],other.events);self.assertEqual(m.count,other.m.count)
            self.assertEqual(z.snapshot(),other.snapshot())
            self.assertTrue(C.replay(a,m,z.root_task,z.certificate))
            row=next(iter(z.goal_choices.used.values()))
            t,code,p=GD.use_parts(a,m,row);self.assertIs(t,z.root_task);self.assertIs(p,z.certificate)
            self.assertEqual(len(CC.sources(code)),4)
            self.assertEqual(row.args[0].args[1].op,'goal/widen-demand')
            z.acquire_root_choices();self.assertTrue(z.choices.entries)
            CL.verify_catalogue(a,m,z.choices.catalogue(),64)
            after=resume(z);self.assertEqual(after.status,z.status)

    def test_prefix_custody_and_price_tamper(self):
        a,m=arena();z=deeper(a,m)
        space=z.goal_choices.demands[z.root_task];s=CC.initial(a,space,True,True)
        for _ in range(100):
            kind,s,obs,quote,wire=CC.advance(a,m,s)
            if obs.args[4].op=='goal/space':break
        self.assertGreater(quote,0)
        launch=obs.args[4];d=launch.args[1]
        self.assertIs(CC.candidates(a,m,z.root_task,d),launch.args[2])
        bad=a.call(d.op,*d.args[:4],a.datum(()),d.args[5])
        with self.assertRaises(Invalid):CC.candidates(a,m,z.root_task,bad)
        bad=a.call(d.op,*d.args[:5],a.seq())
        with self.assertRaises(Invalid):CC.candidates(a,m,z.root_task,bad)
        bad=a.call(s.op,*s.args[:5],a.atom(s.args[5].atom+1),*s.args[6:])
        with self.assertRaises(Invalid):CC.validate(a,m,space,bad,True,True)
        with self.assertRaises(Invalid):CC.validate(a,m,space,s,True,False)
        with patch.object(CR,'advance',side_effect=Stop('test branch bound')):
            with self.assertRaises(Stop):CC.advance(a,m,s)

    def test_fixed_arm_collects_progress_without_purchase(self):
        a,m=arena();z=deeper(a,m,dict(CONFIG,cold_purchase=False))
        space=z.goal_choices.demands[z.root_task];s=CC.initial(a,space,True,False)
        for _ in range(200):
            kind,s,obs,quote,wire=CC.advance(a,m,s);self.assertEqual(quote,0)
        self.assertGreater(s.args[4].atom,0);self.assertGreater(s.args[7].atom,0)
        self.assertEqual(s.args[5].atom,0)
        self.assertIsNotNone(CC.validate(a,m,space,s,True,False))

    def test_small_source_keeps_cp51_producer(self):
        a,m=arena();z=episode(a,m,CL.empty(a),lambda x:x+17==51,CONFIG)
        self.assertFalse(events(z,'cold_composition_offered'))
        self.assertTrue(events(z,'cold_acquisition_offered'))
        for _ in range(300):
            if z.status!='searching':break
            z.expand()
        self.assertEqual(z.status,'certificate_candidate')
        self.assertFalse(z.goal_choices.widened)

if __name__=='__main__':unittest.main()
