"""Exposed engineering controls; actual CP46 source route, no supplied answer."""
import collections,unittest
from tranche46_controls import obtain,CONFIG
from tranche44_controls import discard
from tranche42_controls import events
from tranche2_controls import arena
from psolve import construction_learning as CL,proof_transfer as PT,scoped_proof as C,terms as T,discovery as D
from psolve.program_kernel import Invalid

CFG=dict(CONFIG,proof_transfer=True)

def source():
    e=obtain();a=e.a;t=e.root_task
    for k in tuple(e.agenda.groups[t].jobs):
        j=e.agenda.jobs[k]
        if j.lane!='goal-revision':discard(e,j,'exposed isolate body source')
    for _ in range(9000):
        if e.status!='searching':break
        e.expand()
    assert e.status=='certificate_candidate'
    return e

def transfer(e,endpoint=66,domain=None):
    a,m=e.a,e.m;x=T.var('x')
    t=C.task(a,a.term(T.exists(x,T.integers(None,None) if domain is None else domain,((x*4)+2)*3==endpoint)))
    z=D.Discovery(a,m,t,CFG);z.choices.inherit(e.choices.catalogue());z.initialize()
    return z

class TransferControls(unittest.TestCase):
    def test_changed_shape_natural_consumption_and_exact_resume(self):
        e=source();z=transfer(e);a,m=z.a,z.m;t=z.root_task
        self.assertFalse(z.choices.candidates(t)) # old rigid whole shape cannot execute
        plans=PT.plans(a,m,t,z.choices.inherited)
        self.assertTrue(plans.args)
        self.assertEqual(len(plans.args[0].args[4].args),3)
        # Resume from a live inherited worklet with the independent trusted catalogue.
        a.m=None;wire=z.snapshot();tw=a.pack(z.task);cw=a.pack(z.choices.inherited);a.m=m
        b,n=arena();b.m=None
        other=D.Discovery.restore_object(b,n,b.unpack(tw),CFG,b.unpack(wire),trusted_choices=b.unpack(cw))
        n.paid=m.paid;n.count=collections.Counter(m.count);b.m=n
        offset=len(z.events)
        for _ in range(50):
            if z.status!='searching':break
            z.expand();other.expand()
        self.assertEqual(z.status,'certificate_candidate')
        self.assertTrue(events(z,'proof_transfer_used'))
        # Compare exact runtime state, work ledger and event suffix before replay.
        a.m=None;b.m=None
        self.assertEqual(other.snapshot(),z.snapshot())
        self.assertEqual(other.events,z.events[offset:])
        self.assertEqual(m.paid,n.paid);self.assertEqual(m.count,n.count)
        a.m=m;b.m=n
        self.assertTrue(C.replay(a,m,t,z.certificate))
        # Root proof already valid before optional acquisition.
        self.assertNotIn(z.certificate,z.choices.examples)
        z.acquire_root_choices();self.assertIn(z.certificate,z.choices.examples)

    def test_wrong_and_unowned_refusal(self):
        e=source();z=transfer(e,endpoint=65);a,m=z.a,z.m;t=z.root_task
        ps=PT.plans(a,m,t,z.choices.inherited);self.assertTrue(ps.args)
        with self.assertRaises(Invalid):PT.execute(a,m,t,z.choices.inherited,ps.args[0])
        with self.assertRaises(Invalid):PT.execute(a,m,t,CL.empty(a),ps.args[0])
        # Bounded domain creates new open membership requirements; no cached truth.
        z=transfer(e,domain=T.integers(0,1));ps=PT.plans(a,m,z.root_task,z.choices.inherited)
        self.assertTrue(ps.args)
        with self.assertRaises(Invalid):PT.execute(a,m,z.root_task,z.choices.inherited,ps.args[0])

    def test_local_post_certificate_cutoff_preserves_checked_report(self):
        from psolve import curriculum as CU
        from tranche8_controls import row
        a,m=arena()
        data=dict(schema=CU.SCHEMA,branch_paid_cap=2000000,branch_steps=700,
                  tasks=[row('train','True and True'),row('validate','2+3==5'),row('transfer','3+4==7')])
        s=CU.Curriculum(a,m,CFG,CU.plan(a,data),selective=False);s.start()
        for _ in range(700):
            if s.active.status!='searching':break
            s.active.expand()
        self.assertEqual(s.active.status,'certificate_candidate')
        old=s.catalogue
        # Deliberately inject a local acquisition interruption only after a
        # real root proof. The ordinary external replay must still occur.
        def cutoff():raise CU.LocalStop('injected post-certificate control')
        s.active.acquire_root_choices=cutoff
        s.finish('certified',safe=True)
        r=s.history[0]
        self.assertEqual(r.args[1].atom,'certified')
        self.assertIs(r.args[7],old)
        self.assertIn('post-certificate acquisition bounded',r.args[11].atom)
        self.assertIsNot(r.args[2],a.atom(None))

if __name__=='__main__':unittest.main()
