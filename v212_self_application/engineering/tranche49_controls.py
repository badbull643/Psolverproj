"""Exposed CP49 engineering controls, no manual candidate or route isolation."""
import collections,unittest
from unittest.mock import patch
from tranche48_controls import CONFIG as OLD,finish
from tranche2_controls import arena
from tranche42_controls import events
from psolve import discovery as D,terms as T,scoped_proof as C
from psolve import construction_learning as CL,induced_interfaces as IF,durable_fragments as DF
from psolve.program_kernel import Invalid

CONFIG=dict(OLD,induced_interfaces=True)

def episode(a,m,cat,body,config=CONFIG):
    x=T.var('x')
    t=C.task(a,a.term(T.exists(x,T.integers(None,None),body(x))))
    z=D.Discovery(a,m,t,config)
    if cat is not CL.empty(a):z.choices.inherit(cat)
    z.initialize();return z

def train(z):
    finish(z);assert z.status=='certificate_candidate'
    assert C.replay(z.a,z.m,z.root_task,z.certificate)
    z.acquire_root_choices();return z.choices.catalogue()

def restore(z):
    a,m=z.a,z.m;a.m=None
    wire=z.snapshot();task=a.pack(z.task);cat=a.pack(z.choices.inherited)
    b,n=arena();b.m=None
    o=D.Discovery.restore_object(b,n,b.unpack(task),CONFIG,b.unpack(wire),trusted_choices=b.unpack(cat))
    n.paid=m.paid;n.count=collections.Counter(m.count);b.m=n;a.m=m
    return o

class InductionControls(unittest.TestCase):
    def test_actual_missing_interface_then_deeper_transfer(self):
        a,m=arena()
        with patch.object(DF,'flow',side_effect=AssertionError('old flow called')):
            z=episode(a,m,CL.empty(a),lambda x:x+4==13);cat=train(z)
            self.assertEqual(len(z.choices.bundles),1)
            z=episode(a,m,cat,lambda x:7*x==77);cat=train(z)
            self.assertEqual(len(z.choices.bundles),2)
            z=episode(a,m,cat,lambda x:(x+5)*3==66)
            ps=IF.plans(a,m,z.root_task,cat)
            self.assertEqual(len(ps.args),8)
            self.assertTrue(all(sum(not r.args[5].atom for r in p.args[5].args)==1 for p in ps.args))
            other=restore(z);offset=len(z.events)
            for _ in range(9000):
                if z.status!='searching':break
                z.expand();other.expand()
            self.assertEqual(z.status,'certificate_candidate')
            self.assertTrue(events(z,'proof_transfer_used'))
            self.assertGreater(len(events(z,'proof_transfer_refused')),0)
            a.m=None;other.a.m=None
            self.assertEqual(z.snapshot(),other.snapshot());self.assertEqual(z.events[offset:],other.events);self.assertEqual(m.count,other.m.count)
            a.m=m;other.a.m=other.m
            cat=train(z);self.assertEqual(len(z.choices.bundles),3)
            self.assertEqual(z.choices.entries[-1].op,'definition/choice-origin-induced')
            CL.verify_catalogue(a,m,cat,64)
            after=restore(z);self.assertEqual(after.status,z.status)
            y=episode(a,m,cat,lambda x:5*((x+8)*4)==260)
            finish(y);self.assertEqual(y.status,'certificate_candidate')
            self.assertTrue(events(y,'proof_transfer_used'))
            receipt=a.unpack(events(y,'proof_transfer_used')[0]['receipt'])
            self.assertTrue(all(r.args[5].atom for r in receipt.args[0].args[5].args))
            self.assertTrue(C.replay(a,m,y.root_task,y.certificate))

    def test_non_equality_refusal_and_repeated_hole(self):
        a,m=arena();z=episode(a,m,CL.empty(a),lambda x:T.wrap(1000)<=x+20);cat=train(z)
        y=episode(a,m,cat,lambda x:T.wrap(700)<=(x+10)+5);finish(y)
        self.assertTrue(events(y,'proof_transfer_used'))
        self.assertTrue(C.replay(a,m,y.root_task,y.certificate))
        y=episode(a,m,cat,lambda x:(x+10)+5<=700)
        plans=IF.plans(a,m,y.root_task,cat)
        self.assertTrue(plans.args)
        with self.assertRaises(Invalid):IF.execute(a,m,y.root_task,cat,plans.args[0])
        y=episode(a,m,cat,lambda x:T.wrap(700)<=x+x+5)
        self.assertFalse(IF.plans(a,m,y.root_task,cat).args)

    def test_tampered_projector_and_mode_refusal(self):
        a,m=arena();z=episode(a,m,CL.empty(a),lambda x:x+4==13);cat=train(z)
        b=cat.args[2].args[0];e,c,fs=b.args;f=fs.args[0];pc=f.args[3]
        badpc=a.call(pc.op,*pc.args[:2],pc.args[3],pc.args[2])
        badf=a.call(f.op,*f.args[:3],badpc,*f.args[4:])
        bad=a.call(cat.op,*cat.args[:2],a.seq(a.call(b.op,e,c,a.seq(badf))))
        with self.assertRaises(Invalid):CL.verify_catalogue(a,m,bad,64)
        with self.assertRaises(Invalid):episode(a,m,cat,lambda x:x+8==16,OLD)
        legacy=episode(a,m,CL.empty(a),lambda x:x+4==13,OLD);oldcat=train(legacy)
        with self.assertRaises(Invalid):episode(a,m,oldcat,lambda x:x+8==16)

if __name__=='__main__':unittest.main()
