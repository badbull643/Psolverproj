"""Exposed tests: actual checked source episodes, no supplied cuts or witnesses."""
import unittest
from unittest.mock import patch
from tranche2_controls import arena
from tranche42_controls import events
from tranche49_controls import episode,train
from tranche50_controls import resume
from tranche52_controls import deeper
from tranche53_controls import bounded,finish,CONFIG as OLD
from psolve import cut_interfaces as CI,graph_interfaces as GI,construction_learning as CL,scoped_proof as C
from psolve import durable_fragments as DF,proof_transfer as PT
from psolve.program_kernel import Invalid

CONFIG=dict(OLD,cut_interfaces=True,cut_wide=False)
WIDE=dict(CONFIG,cut_wide=True)

def sources(config=CONFIG):
    a,m=arena();z=deeper(a,m,config);cat=train(z)
    y=bounded(a,m,cat,0,100,lambda x:x-17==35,config);cat=train(y)
    assert len(y.choices.entries)==2
    assert not y.choices.bundles
    return a,m,y,cat

class CutControls(unittest.TestCase):
    def test_composite_multisource_new_topology_and_resume(self):
        a,m,y,cat=sources()
        bundles=[CI.compile_origin(a,m,e) for e in y.choices.entries]
        self.assertEqual([len(c.args[2].args) for c in bundles[0].args[1].args],[2,1])
        self.assertEqual(len(bundles[1].args[1].args),1)
        with patch.object(DF,'flow',side_effect=AssertionError('old adapter')),patch.object(PT,'peel',side_effect=AssertionError('old matcher')):
            z=bounded(a,m,cat,5,90,lambda x:19*(11*x)-7==1038,CONFIG)
            self.assertFalse(GI.plans(a,m,z.root_task,cat).args)
            self.assertTrue(events(z,'cold_acquisition_offered'))
            ps=CI.plans(a,m,z.root_task,cat);self.assertEqual(len(ps.args),2)
            for p in ps.args:self.assertEqual(len({l.args[0].args[0].args[0] for l in p.args[4].args}),2)
            for _ in range(12):z.expand()
            j=next(j for j in z.agenda.jobs.values() if j.lane=='cut-transfer')
            self.assertGreater(j.state.args[5].atom,2)
            other=resume(z);offset=len(z.events)
            while z.status=='searching':z.expand();other.expand()
            self.assertEqual(z.status,'certificate_candidate')
            self.assertEqual(z.events[offset:],other.events);self.assertEqual(m.count,other.m.count)
            self.assertEqual(z.snapshot(),other.snapshot())
            receipt=a.unpack(events(z,'cut_transfer_used')[0]['receipt'])
            self.assertIs(CI.execute(a,m,z.root_task,cat,receipt.args[0]),receipt)
            self.assertTrue(C.replay(a,m,z.root_task,z.certificate))
            z.acquire_root_choices()
            origins=[e for e in z.choices.entries if e.op=='definition/choice-origin-cut']
            self.assertEqual(len(origins),1)
            CL.verify_catalogue(a,m,z.choices.catalogue(),64)
            self.assertTrue(CI.compile_origin(a,m,origins[0]).args[1].args)
            resume(z)

    def test_wide_distinct_and_repeated_occurrence_ports(self):
        a,m,y,cat=sources(WIDE)
        for formula,count in ((lambda x:19*(11*(x-7))+5==4812,5),(lambda x:17*(17*(x-7))+5==6652,5),(lambda x:19*(11*(x-7))+5-4==4808,6)):
            z=bounded(a,m,cat,0,100,formula,WIDE)
            self.assertFalse(CI.plans(a,m,z.root_task,cat,False).args)
            ps=CI.plans(a,m,z.root_task,cat,True);self.assertTrue(ps.args)
            self.assertEqual(len(ps.args[0].args[1].args[1].args),count)
            finish(z);self.assertTrue(events(z,'cut_transfer_used'))
            self.assertTrue(C.replay(a,m,z.root_task,z.certificate))
            self.assertEqual(len(ps.args[0].args[4].args),count-2)
            self.assertTrue(CI.execute(a,m,z.root_task,cat,ps.args[0]))
            z.acquire_root_choices()
            self.assertTrue(any(e.op=='definition/choice-origin-cut' for e in z.choices.entries))
            CL.verify_catalogue(a,m,z.choices.catalogue(),64)
            resume(z)

    def test_competing_refusals_tampered_prefix_and_scope(self):
        a,m,y,cat=sources()
        z=bounded(a,m,cat,40,60,lambda x:19*(11*x)-7==1038,CONFIG)
        ps=CI.plans(a,m,z.root_task,cat);self.assertEqual(len(ps.args),2)
        s=CI.initial(a,ps);refused=0
        for _ in range(500):
            status,s,obs=CI.advance(a,m,s)
            if status=='refused':refused+=1
            if status in ('checked','exhausted'):break
        self.assertEqual((status,refused),('exhausted',2))
        self.assertIs(CI.validate(a,m,z.root_task,cat,s,False),s)
        changed=a.call(s.op,*s.args[:4],a.seq(),s.args[5])
        with self.assertRaises(Invalid):CI.validate(a,m,z.root_task,cat,changed,False)
        p=ps.args[0];bad=a.call(p.op,*p.args[:3],a.call('term/const',a.atom(7)),*p.args[4:])
        with self.assertRaises(Invalid):CI.execute(a,m,z.root_task,cat,bad)
        scoped=C.task(a,z.root_task.args[0],C.context(a,(a.call('term/const',a.atom(True)),)))
        self.assertFalse(CI.plans(a,m,scoped,cat,True).args)
        r=episode(a,m,cat,lambda x:(x+2)*(x+2)==49,WIDE)
        self.assertFalse(CI.plans(a,m,r.root_task,cat,True).args)
        e=y.choices.entries[0];bad=a.call(e.op,*e.args[:3],a.atom(None))
        with self.assertRaises(Invalid):CI.compile_origin(a,m,bad)

if __name__=='__main__':unittest.main()
