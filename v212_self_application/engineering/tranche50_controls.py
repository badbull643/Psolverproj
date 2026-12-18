"""Exposed CP50 controls; proof requests are ordinary original tasks."""
import collections,unittest
from unittest.mock import patch
from tranche49_controls import CONFIG as OLD,episode,train,finish
from tranche2_controls import arena
from tranche42_controls import events
from psolve import discovery as D,terms as T,scoped_proof as C
from psolve import construction_learning as CL,induced_interfaces as IF,hypothesis_runtime as HR
from psolve.program_kernel import Invalid
from psolve.residual_unified import Stop

CONFIG=dict(OLD,hypothesis_program=True,hypothesis_policy=True)

def source():
    a,m=arena();cat=CL.empty(a)
    cat=train(episode(a,m,cat,lambda x:x+4==13,CONFIG))
    cat=train(episode(a,m,cat,lambda x:7*x==77,CONFIG))
    return a,m,cat

def resume(z):
    a,m=z.a,z.m;a.m=None
    tw=a.pack(z.task);cw=a.pack(z.choices.inherited);wire=z.snapshot()
    b,n=arena();b.m=None
    other=D.Discovery.restore_object(b,n,b.unpack(tw),z.config,b.unpack(wire),trusted_choices=b.unpack(cw))
    n.paid=m.paid;n.count=collections.Counter(m.count);b.m=n;a.m=m
    return other

def run_program(a,m,t,cat,p):
    (status,x,obs),price=HR.measured(a,m,HR.begin,t,cat,p)
    for _ in range(HR.MAX_SLICES):
        if status!='active':break
        (status,x,obs),n=HR.measured(a,m,HR.advance,x);price+=n
    return status,x,price

class HypothesisControls(unittest.TestCase):
    def test_evidence_rank_and_exact_active_resume(self):
        a,m,cat=source();z=episode(a,m,cat,lambda x:(x+5)*3==66,CONFIG)
        plans=z.proof_plans(z.root_task);self.assertEqual(len(plans.args),8)
        sel=a.unpack(events(z,'hypothesis_policy_selected')[0]['policy'])
        chosen=HR.pick(a,m,plans,sel,a.seq());self.assertIsNot(chosen,plans.args[0])
        self.assertTrue(HR.support(sel,chosen,HR.unknowns(chosen)[0]))
        self.assertGreater(sel.args[3].atom,0)
        # Resume in the middle of a real local request sequence, not at
        # the CP49 atomic producer boundary.
        for _ in range(5):z.expand()
        self.assertTrue(events(z,'hypothesis_program_step'))
        j=next(j for j in z.agenda.jobs.values() if j.lane=='proof-transfer')
        self.assertEqual(j.state.args[3].op,'hypothesis/frame')
        self.assertGreater(j.state.args[3].args[7].atom,0)
        other=resume(z);offset=len(z.events)
        for _ in range(9000):
            if z.status!='searching':break
            z.expand();other.expand()
        self.assertEqual(z.status,'certificate_candidate')
        self.assertEqual(len(events(z,'hypothesis_candidate_started')),1)
        self.assertFalse(events(z,'hypothesis_checked_refusal'))
        self.assertTrue(events(z,'proof_transfer_used'))
        a.m=None;other.a.m=None
        self.assertEqual(z.snapshot(),other.snapshot());self.assertEqual(z.events[offset:],other.events)
        self.assertEqual(m.paid,other.m.paid);self.assertEqual(m.count,other.m.count)
        a.m=m;other.a.m=other.m
        receipt=a.unpack(events(z,'proof_transfer_used')[0]['receipt'])
        self.assertIs(IF.execute(a,m,z.root_task,cat,chosen),receipt)
        self.assertTrue(C.replay(a,m,z.root_task,z.certificate))
        cat=train(z);self.assertEqual(len(z.choices.bundles),3)
        resume(z)
        y=episode(a,m,cat,lambda x:5*((x+8)*4)==260,CONFIG)
        finish(y);self.assertTrue(events(y,'proof_transfer_used'))
        self.assertTrue(C.replay(a,m,y.root_task,y.certificate))

    def test_refusal_exact_prefix_and_tamper(self):
        a,m,cat=source();cfg=dict(CONFIG,hypothesis_policy=False)
        z=episode(a,m,cat,lambda x:(x+5)*3==66,cfg);plans=z.proof_plans(z.root_task)
        pol=a.unpack(events(z,'hypothesis_policy_selected')[0]['policy'])
        self.assertEqual(pol.args[3].atom,IF.PROBE_CREDIT)
        p=HR.pick(a,m,plans,pol,a.seq());self.assertIs(p,plans.args[0])
        status,bad,price=run_program(a,m,z.root_task,cat,p)
        self.assertEqual(status,'refused');self.assertEqual(bad.args[2].op,'hypothesis/leaf-request')
        with self.assertRaises(Invalid) as exc:IF.execute(a,m,z.root_task,cat,p)
        self.assertEqual(str(exc.exception),bad.args[3].atom)
        record=a.call('hypothesis/refusal-record',bad,a.atom(price));past=a.seq(record)
        state=HR.state(a,plans,pol,past,None,0)
        self.assertIs(HR.validate(a,m,z.root_task,cat,plans,state,False),state)
        self.assertIsNot(HR.pick(a,m,plans,pol,past),p)
        tamper=a.call('hypothesis/refusal-record',bad,a.atom(price+1))
        with self.assertRaises(Invalid):HR.validate(a,m,z.root_task,cat,plans,HR.state(a,plans,pol,a.seq(tamper),None,0),False)
        forged=a.call(bad.op,*bad.args[:2],a.atom(None),bad.args[3])
        with self.assertRaises(Invalid):HR.validate(a,m,z.root_task,cat,plans,HR.state(a,plans,pol,a.seq(a.call(record.op,forged,a.atom(price))),None,0),False)
        # A resource cutoff raises Stop, never a checked refusal.
        (status,active,_),cost=HR.measured(a,m,HR.begin,z.root_task,cat,p)
        self.assertEqual(status,'active')
        class Cut:
            def pay(self,*args):raise Stop('control cutoff')
        with self.assertRaises(Stop):HR.measured(a,Cut(),HR.advance,active)
        invalid=HR.state(a,plans,pol,a.seq(),active,cost+1)
        with self.assertRaises(Invalid):HR.validate(a,m,z.root_task,cat,plans,invalid,False)

    def test_inequality_and_repeated_hole_boundary(self):
        a,m=arena();cat=train(episode(a,m,CL.empty(a),lambda x:T.wrap(1000)<=x+20,CONFIG))
        y=episode(a,m,cat,lambda x:T.wrap(700)<=(x+10)+5,CONFIG);finish(y)
        self.assertTrue(events(y,'proof_transfer_used'));self.assertTrue(C.replay(a,m,y.root_task,y.certificate))
        y=episode(a,m,cat,lambda x:(x+10)+5<=700,CONFIG)
        plans=y.proof_plans(y.root_task);self.assertTrue(plans.args)
        st,bad,_=run_program(a,m,y.root_task,cat,plans.args[0]);self.assertEqual(st,'refused')
        y=episode(a,m,cat,lambda x:T.wrap(700)<=x+x+5,CONFIG)
        self.assertFalse(y.proof_plans(y.root_task).args)

if __name__=='__main__':unittest.main()
