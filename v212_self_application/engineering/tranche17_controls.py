"""Exposed structural representation controls. Not a discovery trial."""
import unittest
from tranche2_controls import engine
from tranche6_controls import exact_resume
from tranche15_controls import finish,until
from tranche16_controls import TERM,fixture,reports
from psolve import information_tasks as I, representation_tasks as RP, scoped_proof as C
from psolve.proof_frontier import ProofFrontier
from psolve.program_kernel import Invalid
from psolve.task_runtime import TaskRuntime


def representations(e):
    return [(q,r) for q,r in e.tasks.memo.items() if q.op=='task/representation']


def checked_rep(e,t):
    a=e.a;p=I.compute(a,e.m,t,e.tasks.memo)
    r=a.call('task/result',t,I.binding(a,t,p),p)
    memo=dict(e.tasks.memo);memo[t]=r
    q=RP.task(a,r);data=RP.compute(a,e.m,q,memo)
    return q,a.call('task/result',q,RP.binding(a,q,data),data),memo


def graph_fixture(mode):
    # Handwire an exposed legal proof graph with receipts from a prior
    # actual worker, not a new mathematical solution or trial.
    e,t,l,r=fixture();a=e.a;m=e.m
    record=t.args[3].args[0];eq=record.args[0].args[0]
    left,right=l.args[0],r.args[0]
    other=a.call('term/and',left,eq)  # distinct exact task, left unexpanded
    if mode=='forget':
        u=a.call('term/or',eq,left);v=a.call('term/and',eq,right)
        edges=[(u,'or-left',(eq,)),(u,'or-right',(left,)),(v,'and-intro',(eq,right))]
    elif mode=='interaction':
        u=a.call('term/and',left,right);v=a.call('term/or',right,other)
        edges=[(u,'and-intro',(left,right)),(v,'or-left',(right,)),(v,'or-right',(other,))]
    else:
        u=a.call('term/or',left,right);v=a.call('term/and',right,other)
        edges=[(u,'or-left',(left,)),(u,'or-right',(right,)),(v,'and-intro',(right,other))]
    root=a.call('term/or',u,v);f=ProofFrontier(a,m,64)
    for head,rule,needs in [(root,'or-left',(u,)),(root,'or-right',(v,)),*edges]:f.append(head,rule,(),needs)
    graph=f.snapshot()
    blocked=a.seq(*(a.call('information/blocked',edge,a.atom(0),a.datum('all available bounded alternatives exhausted')) for edge in graph.args[0].args[:2]))
    q=a.call('task/information',C.task(a,root),graph,blocked,a.seq(record) if mode=='forget' else a.seq(),a.seq())
    return e,q,l,r,C.task(a,other)


class RepresentationControls(unittest.TestCase):
    def test_live_question_is_consumed_without_proof_authority(self):
        e=finish(engine(TERM));a=e.a
        q,r=representations(e)[0];p=r.args[2]
        i,ir=reports(e)[0];self.assertIs(q.args[1],ir)
        self.assertIs(RP.compute(a,e.m,q,e.tasks.memo),p)
        self.assertEqual(set(p.args[1].args[0].args),set(ir.args[2].args[1].args))
        self.assertFalse(p.args[1].args[1].args)
        self.assertEqual(len(p.args[2].args),4)
        self.assertIsNot(p.args[3],a.atom(None))
        self.assertEqual(len(p.args[4].args),2)
        self.assertTrue(any(x.args[2].atom=='substitutable' for x in p.args[5].args))
        requests=[v for v in e.events if v['status']=='representation_question_consumed' and v['dependency_status']=='open']
        self.assertEqual(len(requests),2)
        self.assertTrue(all(a.unpack(v['request']).op=='task/return' for v in requests))
        self.assertEqual(e.status,'unresolved');self.assertIsNone(e.certificate)
        with self.assertRaises(Invalid):e.tasks.value_proof(q)
        with self.assertRaises(Invalid):C.replay(a,e.m,e.root_task,p)

    def test_safe_forgetting_is_relative_to_full_route_vector(self):
        e,t,l,r,_=graph_fixture('forget');a=e.a
        q,rec,memo=checked_rep(e,t);p=rec.args[2]
        keep,forgot=p.args[1].args
        self.assertEqual(keep.args,(r,));self.assertEqual(forgot.args,(l,))
        boundary,vs,_=RP.vectors(a,e.m,memo[t].args[2])
        bit=1<<boundary.index(l)
        self.assertTrue(all(vs[s]==vs[s^bit] for s in range(len(vs))))
        self.assertEqual(len(p.args[2].args),2)
        # Root alone is already reachable by checked source, but forgetting
        # the second route's exact debt still changes the full profile.
        self.assertIsNot(p.args[3],a.atom(None))
        self.assertEqual(len(p.args[4].args),1)
        self.assertIs(p.args[4].args[0].args[0],r)
        self.assertTrue(all(x.args[0] in t.args[1].args[0].args for x in t.args[2].args))

    def test_joint_need_and_substitution_are_context_relative(self):
        e,t,l,r,other=graph_fixture('interaction');a=e.a
        q,rec,memo=checked_rep(e,t);p=rec.args[2]
        boundary,vs,_=RP.vectors(a,e.m,memo[t].args[2])
        labels=set()
        for b,c,label,mask,bits in (x.args for x in p.args[5].args):
            x,y=1<<boundary.index(b),1<<boundary.index(c);s=mask.atom
            self.assertFalse(s&(x|y));v,vx,vy,vxy=vs[s],vs[s|x],vs[s|y],vs[s|x|y]
            expected=vxy&~(v|vx|vy) if label.atom=='joint-needed' else vx&vy&~v
            self.assertEqual(bits.atom,expected);self.assertGreater(expected,0);labels.add(label.atom)
        self.assertEqual(labels,{'joint-needed','substitutable'})

    def test_question_priority_changes_order_not_plan_identity(self):
        e,t,l,r,_=graph_fixture('rank');a=e.a
        q,rec,memo=checked_rep(e,t)
        original=I.plans(a,e.m,t,memo[t].args[2]);self.assertEqual(len(original.args),2)
        # Deliberately exercise both incoming orders; richer route
        # discrimination is independent of the original enumeration order.
        incoming=a.seq(*sorted(original.args,key=lambda p:p.args[0].args[0] is r))
        self.assertIs(incoming.args[0].args[0].args[0],l)
        ranked=RP.order_plans(a,e.m,rec,incoming)
        self.assertIs(ranked.args[0].args[0].args[0],r)
        self.assertEqual(set(ranked.args),set(incoming.args))

    def test_same_observed_debt_retains_both_controls(self):
        e=finish(engine(TERM.replace('forall(y,integers(0,2),y==y)','forall(x,integers(0,2),x==x)')))
        q,r=representations(e)[0];p=r.args[2];self.assertEqual(len(p.args[2].args),2)
        self.assertEqual(len(p.args[4].args),1);self.assertEqual(len(q.args[1].args[0].args[2].args),2)
        self.assertIsNone(e.certificate)

    def test_foreign_source_and_forged_projection_rejected(self):
        e=finish(engine(TERM));a=e.a;q,r=representations(e)[0];p=r.args[2]
        with self.assertRaises(Invalid):RP.compute(a,e.m,q,{})
        keep,forgot=p.args[1].args
        fake=a.call('evidence/representation',q,a.call('representation/projection',a.seq(),keep),*p.args[2:])
        row=a.call('task/result',q,RP.binding(a,q,fake),fake)
        s=e.tasks.snapshot();forged=a.call('runtime/task-graph',s.args[0],a.seq(*(row if x is r else x for x in s.args[1].args)),*s.args[2:])
        with self.assertRaises(Invalid):TaskRuntime.restore(a,e.m,e.config['frontier_states'],lambda x:None,forged)

    def test_resume_while_representation_and_actual_question_pending(self):
        for kind in ('task/representation','task/return'):
            e=until(engine(TERM),lambda z:any(j.kind=='information-demand' and j.status=='waiting' and j.waiting.op==kind for j in z.agenda.jobs.values()))
            exact_resume(e,1000);self.assertEqual(e.status,'unresolved')


if __name__=='__main__':unittest.main()
