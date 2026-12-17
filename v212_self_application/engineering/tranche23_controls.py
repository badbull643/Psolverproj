"""Exposed proof-dependency interface reuse, never discovery benchmarks."""
import unittest
from tranche2_controls import engine
from tranche6_controls import exact_resume
from tranche15_controls import finish,until
from tranche16_controls import TERM,NESTED,reports
from psolve import information_tasks as I,representation_tasks as RP,interface_reuse as IR,scoped_proof as C,proof_rules as Q
from psolve.proof_frontier import ProofFrontier
from psolve.program_kernel import Invalid

SECOND=TERM.replace('1==1','3==3').replace('2==2','4==4').replace('forall(x,','forall(z,').replace('x==x','z==z').replace('forall(y,','forall(w,').replace('y==y','w==w')
TRANSFER=f'({TERM} or {SECOND})'
DIFFERENT='((forall(x,integers(0,2),x==x) or forall(y,integers(0,2),y==y)) or (forall(z,integers(0,2),z==z) or (3==3 and forall(w,integers(0,2),w==w))))'

def reps(e):return [(q,r) for q,r in e.tasks.memo.items() if q.op=='task/representation']


class InterfaceControls(unittest.TestCase):
    def test_live_acquisition_and_reuse_of_full_support_and_cut_profiles(self):
        e=engine(NESTED);a=e.a
        self.assertFalse(e.interfaces.sources);self.assertFalse(e.interfaces.uses)
        finish(e)
        self.assertEqual(e.status,'unresolved');self.assertIsNone(e.certificate)
        self.assertEqual(len(e.interfaces.sources),4);self.assertEqual(len(e.interfaces.uses),2)
        r0,r1=[r for q,r in reports(e)]
        key,source,result,work=e.interfaces.uses[0].args
        self.assertIs(source,r0);self.assertIs(result,r1)
        self.assertEqual(key.args[0].atom,'observed-incidence')
        self.assertGreater(work.atom,0)
        p0,p1=r0.args[2],r1.args[2]
        self.assertTrue(set(p0.args[1].args).isdisjoint(p1.args[1].args))
        for p in (p0,p1):
            root=p.args[2].args[0];boundary=p.args[1]
            self.assertEqual(root.args[1].atom,'conditional-route')
            self.assertEqual(root.args[2].args,tuple(a.seq(q) for q in boundary.args))
            self.assertEqual(root.args[3].args,(boundary,))
        self.assertIs(I.compute(a,e.m,r1.args[0],e.tasks.memo),p1)
        key,source,result,work=e.interfaces.uses[1].args
        self.assertEqual(key.args[0].atom,'full-route-profile')
        self.assertIs(result,reps(e)[1][1]);self.assertIs(source,reps(e)[0][1])
        self.assertIs(RP.compute(a,e.m,result.args[0],e.tasks.memo),result.args[2])
        self.assertFalse(e.learn.entries);self.assertFalse(e.growth.defs)
        for r in (r1,result):
            with self.assertRaises(Invalid):e.tasks.value_proof(r.args[0])

    def test_reused_interface_generates_fresh_actual_return_requests(self):
        e=finish(engine(TRANSFER));a=e.a
        self.assertEqual(e.status,'unresolved');self.assertEqual(len(e.interfaces.uses),2)
        old,new=[r for _,r in reports(e)]
        source_lifts={r.args[0] for r in old.args[0].args[3].args}
        target_lifts={r.args[0] for r in new.args[0].args[3].args}
        self.assertTrue(target_lifts-source_lifts)
        p=new.args[2];profile=p.args[2].args[0]
        self.assertEqual(profile.args[3].args,(p.args[1],))
        plans=I.plans(a,e.m,new.args[0],p)
        self.assertEqual(len(plans.args),2)
        target_returns={req for plan in plans.args for req in plan.args[1].args}
        self.assertTrue(all(t.op=='task/return' and t.args[1] in target_lifts and t.args[1] not in source_lifts for t in target_returns))
        opened={a.unpack(z['request']) for z in e.events if z['status']=='information_debt_request' and z['task']==a.pack(new.args[0]) and z['dependency_status']=='open'}
        self.assertEqual(opened,target_returns)
        self.assertEqual(sum(z['status']=='representation_question_consumed' and z['task']==a.pack(reps(e)[1][0]) and z['dependency_status']=='open' for z in e.events),2)
        self.assertIs(I.compute(a,e.m,new.args[0],e.tasks.memo),p)
        for plan in plans.args:
            with self.assertRaises(Invalid):I.close_plan(a,e.m,new.args[0],plan,(),e.tasks.memo)
        self.assertFalse(e.tasks.active)

    def test_same_root_support_different_complete_interface_declines(self):
        e=finish(engine(DIFFERENT));a=e.a
        self.assertEqual(len(reports(e)),2);self.assertEqual(len(reps(e)),2)
        self.assertFalse(e.interfaces.uses)
        declines=[r for r in e.events if r['status']=='information_interface_declined']
        self.assertEqual([r['reason'] for r in declines],['observed proof incidence differs','retained full route profiles differ'])
        p0,p1=[r.args[2] for _,r in reports(e)]
        def root_key(p):
            b=p.args[1].args
            return tuple(tuple(b.index(q) for q in family.args) for family in p.args[2].args[0].args[2].args)
        self.assertEqual(root_key(p0),root_key(p1))
        self.assertIsNot(IR.representation_shape(a,e.m,p0)[0],IR.representation_shape(a,e.m,p1)[0])
        for q,r in reports(e):self.assertIs(I.compute(a,e.m,q,e.tasks.memo),r.args[2])
        for q,r in reps(e):self.assertIs(RP.compute(a,e.m,q,e.tasks.memo),r.args[2])

    def test_resume_before_transfer_and_after_transfer_with_real_debt_wait(self):
        for pred in (
            lambda e:len(e.interfaces.sources)==2 and any(j.kind=='information-profile' for j in e.agenda.jobs.values()),
            lambda e:len(e.interfaces.uses)==2 and any(j.kind=='information-demand' and j.status=='waiting' and j.waiting.op=='task/return' for j in e.agenda.jobs.values())
        ):
            e=until(engine(TRANSFER),pred)
            exact_resume(e,1000)
            self.assertEqual(e.status,'unresolved');self.assertEqual(len(e.interfaces.uses),2)

    def test_tampered_contract_source_order_and_missing_source_refused(self):
        e=finish(engine(TRANSFER));a=e.a
        sources,uses=e.interfaces.snapshot().args
        key,src,r,paid=uses.args[0].args
        badkey=a.call('definition/interface-contract',key.args[0],a.atom(None))
        bad=a.call('evidence/interface-use',badkey,src,r,paid)
        wire=a.call('library/information-interfaces',sources,a.seq(bad,*uses.args[1:]))
        with self.assertRaises(Invalid):IR.Book.restore(a,e.m,wire,e.tasks.memo)
        wire=a.call('library/information-interfaces',a.seq(*reversed(sources.args)),uses)
        with self.assertRaises(Invalid):IR.Book.restore(a,e.m,wire,e.tasks.memo)
        with self.assertRaises(Invalid):IR.Book.restore(a,e.m,None,e.tasks.memo)
        with self.assertRaises(Invalid):IR.transfer(a,e.m,r.args[0],src,{})
        with self.assertRaises(Invalid):IR.transfer(a,e.m,src.args[0],src,e.tasks.memo)
        with self.assertRaises(Invalid):IR.transfer(a,e.m,r.args[0],a.call('task/result',src.args[0],src.args[1],a.call('proof/fake')),e.tasks.memo)

    def test_target_transport_links_are_recomputed_not_transferred(self):
        # Exposed legal graph wiring with two actual earlier equality
        # proofs. The real task runtime settles both profile requests.
        e=finish(engine('((1+1==2) and (3+3==6))'));a=e.a;m=e.m
        rt=e.tasks
        def build(eq):
            eqt=C.task(a,eq);rec=rt.memo[eqt]
            l=a.call('term/lt',eq.args[0],Q.const(a,9))
            r=a.call('term/lt',eq.args[1],Q.const(a,9))
            u=a.call('term/and',eq,l);v=a.call('term/and',eq,r);g=a.call('term/or',u,v)
            f=ProofFrontier(a,m,64)
            for head,rule,needs in ((g,'or-left',(u,)),(g,'or-right',(v,)),(u,'and-intro',(eq,l)),(v,'and-intro',(eq,r))):f.append(head,rule,(),needs)
            graph=f.snapshot();blocked=a.seq(*(a.call('information/blocked',edge,a.atom(0),a.datum('all available bounded alternatives exhausted')) for edge in graph.args[0].args[:2]))
            anchor=C.task(a,g);t=a.call('task/information',anchor,graph,blocked,a.seq(rec),a.seq())
            return anchor,t,rec
        rows=[]
        for i,eq in enumerate(e.root.args):
            anchor,t,eqrec=build(eq);owner=a.call('worklet/id',a.atom(500+i))
            self.assertEqual(rt.request(None,anchor)[0],'open')
            self.assertEqual(rt.request(anchor,t,owner=owner)[0],'open')
            if not rows:r=rt.complete_information(t)
            else:r,key=rt.complete_interface(t,rows[0][0])
            self.assertEqual(len(r.args[2].args[4].args),2)
            self.assertTrue(all(link.args[0] is eqrec for link in r.args[2].args[4].args))
            self.assertIs(I.compute(a,m,t,rt.memo),r.args[2])
            rows.append((r,eqrec))
            self.assertIs(rt.detach(owner),t);rt.abandon_proof(anchor,'exposed structural fixture');rt.drain_completed()
        self.assertIsNot(rows[0][1],rows[1][1])
        self.assertTrue(set(rows[0][0].args[2].args[4].args).isdisjoint(rows[1][0].args[2].args[4].args))

    def test_checked_source_and_open_leaf_roles_are_not_interchangeable(self):
        e=finish(engine(NESTED));a=e.a
        source,target=[r for q,r in reports(e)]
        t=target.args[0]
        # Exact same graph but a different bounded-failure interface.
        changed=a.call('task/information',*t.args[:4],a.seq())
        with self.assertRaises(IR.Different):IR.transfer(a,e.m,changed,source,e.tasks.memo)

if __name__=='__main__':unittest.main(verbosity=2)
