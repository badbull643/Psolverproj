"""Exposed CP48 controls; clean source, no supplied partial or answer.
CP46 body/equality feedback and CP45 revision explicitly OFF for both episodes.
The existing typed existential source boundary and generic grammar remain.
"""
import collections,unittest
from tranche47_controls import CFG
from tranche2_controls import arena
from tranche42_controls import events
from psolve import base_objects as O,discovery as D,terms as T,scoped_proof as C
from psolve import construction_learning as CL,durable_fragments as DF
from psolve.program_kernel import Invalid

CONFIG=dict(CFG,durable_fragments=True,body_feedback=False,goal_revision=False)

def finish(e):
    for _ in range(9000):
        if e.status!='searching':break
        e.expand()
    return e

def episode(relation='eq'):
    a,m=arena();x=T.var('x')
    body=x+4==13 if relation=='eq' else T.wrap(1000)<=x+20
    t=C.task(a,a.term(T.exists(x,T.integers(None,None),body)))
    e=D.Discovery(a,m,t,CONFIG);e.initialize();finish(e)
    assert e.status=='certificate_candidate' and e.goal_choices.used
    assert not e.choices.entries and not e.choices.bundles
    e.acquire_root_choices()
    assert len(e.choices.bundles)==1 and events(e,'proof_fragment_acquired')
    return e

def target(e,body):
    a,m=e.a,e.m;x=T.var('x')
    t=C.task(a,a.term(T.exists(x,T.integers(None,None),body(x))))
    z=D.Discovery(a,m,t,CONFIG);z.choices.inherit(e.choices.catalogue());z.initialize()
    return z

def exact_resume(z):
    a,m=z.a,z.m;a.m=None;wire=z.snapshot();task=a.pack(z.task);cat=a.pack(z.choices.inherited);a.m=m
    b,n=arena();b.m=None
    other=D.Discovery.restore_object(b,n,b.unpack(task),CONFIG,b.unpack(wire),trusted_choices=b.unpack(cat))
    n.paid=m.paid;n.count=collections.Counter(m.count);b.m=n
    offset=len(z.events)
    for _ in range(10):
        if z.status!='searching':break
        z.expand();other.expand()
    a.m=None;b.m=None
    assert other.snapshot()==z.snapshot() and n.paid==m.paid and n.count==m.count
    assert other.events==z.events[offset:]
    a.m=m;b.m=n
    return z

class DurableControls(unittest.TestCase):
    def test_natural_adapter_off_equality_and_exact_resume(self):
        e=episode();a,m=e.a,e.m
        b=e.choices.bundles[0];self.assertIs(b.args[1].args[1],a.symbol('term/eq'))
        self.assertIs(b.args[0].args[3].args[0].args[1].children[0],a.symbol('goal/demand'))
        z=target(e,lambda x:(x+5)+7==46)
        self.assertFalse(z.choices.candidates(z.root_task))
        exact_resume(z)
        self.assertEqual(z.status,'certificate_candidate')
        self.assertTrue(events(z,'proof_transfer_used'))
        self.assertTrue(C.replay(a,m,z.root_task,z.certificate))
        self.assertEqual(len(DF.plans(a,m,z.root_task,z.choices.inherited).args),1)

    def test_relation_head_discovered_without_equality_adapter(self):
        e=episode('le');a,m=e.a,e.m
        self.assertIs(e.choices.bundles[0].args[1].args[1],a.symbol('term/le'))
        z=target(e,lambda x:T.wrap(700)<=(x+10)+5)
        finish(z)
        self.assertTrue(events(z,'proof_transfer_used'))
        self.assertTrue(C.replay(a,m,z.root_task,z.certificate))
        # Opposite relation-slot permutation is just a hypothesis. The
        # actual new body fails; no claim of symmetry/commutativity.
        r=target(e,lambda x:(x+10)+5<=700)
        ps=DF.plans(a,m,r.root_task,r.choices.inherited);self.assertTrue(ps.args)
        with self.assertRaises(Invalid):DF.execute(a,m,r.root_task,r.choices.inherited,ps.args[0])
        r.expand()
        self.assertTrue(events(r,'proof_transfer_refused'))
        self.assertFalse(events(r,'proof_transfer_used'))

    def test_tampered_bundle_refused_and_repeated_hole_deferred(self):
        e=episode();a,m=e.a,e.m;cat=e.choices.catalogue();b=cat.args[2].args[0]
        e0,c,fs=b.args;f=fs.args[0];fields=list(f.args);fields[4]=a.symbol('term/mul')
        badf=a.call(f.op,*fields);badb=a.call(b.op,e0,c,a.seq(badf));bad=a.call(cat.op,*cat.args[:2],a.seq(badb))
        with self.assertRaises(Invalid):CL.verify_catalogue(a,m,bad,64)
        z=target(e,lambda x:x+x+5==46)
        self.assertFalse(DF.plans(a,m,z.root_task,z.choices.inherited).args)

if __name__=='__main__':unittest.main()
