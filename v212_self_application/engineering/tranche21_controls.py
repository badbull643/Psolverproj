"""Exposed structural trace acquisition, not mathematical discovery tasks."""
import collections
import unittest
from tranche2_controls import arena,CONFIG
from tranche3_controls import start,finish
from tranche20_controls import lit,inp,ref,pr,tup,typ,lift_name_service
from psolve import dependent_build as DB,scoped_proof as C,proof_rules as Q,terms as T,service_learning as SL
from psolve.discovery import Discovery
from psolve.program_kernel import Invalid

def proofs(a):
    terms=tuple(a.term(T.named('given',T.member(T.var(w),T.var('S')))) for w in ('u','v','w','z'))
    ctx=C.context(a,terms)
    return tuple(C.task(a,x,ctx) for x in terms)

def root(a,anchor,calls):
    return a.call('task/build',anchor,a.seq(*(lit(a,q) for q in calls)),tup(a,*(ref(a,i) for i in range(len(calls)))))

def simple(a):
    ps=proofs(a);d=lift_name_service(a)
    calls=tuple(DB.service_task(a,ps[0],d,(p,)) for p in ps[:3])
    return root(a,ps[0],calls),calls

def returning(a):
    ws=[T.var(w) for w in ('u','v','w')];x,S,R=map(T.var,('x','S','R'))
    universal=T.forall(x,S,T.member(x,R))
    ctx=C.context(a,tuple(a.term(T.named('given',T.And(T.member(w,S),universal))) for w in ws))
    ps=tuple(C.task(a,a.term(T.member(w,R)),ctx) for w in ws)
    ls=tuple(C.task(a,a.term(T.member(w,S)),ctx) for w in ws)
    d=DB.service_definition(a,(typ(a,'object'),typ(a,'proof-request')),
        (inp(a,1),a.call('build/name',ref(a,0)),a.call('build/checked-return',inp(a,0),ref(a,0),ref(a,1))),
        tup(a,ref(a,0),ref(a,1),ref(a,2)),a.call('type/tuple',a.seq(typ(a,'receipt'),typ(a,'name-receipt'),typ(a,'receipt'))))
    calls=tuple(DB.service_task(a,p,d,(C.return_task(a,p,l),l)) for p,l in zip(ps,ls))
    return root(a,ps[0],calls),calls

def choice(a,x,tag,yes,no):return a.call('build/choose-tag',x,a.symbol(tag),yes,no)
def recursive(a):
    anchor=proofs(a)[0]
    base=DB.service_definition(a,(typ(a,'object'),),(),inp(a,0),typ(a,'object'))
    recur=a.call('build/invoke',inp(a,3),inp(a,1),tup(a,pr(a,inp(a,0),0),inp(a,1),inp(a,2),inp(a,3)))
    leaf=a.call('build/invoke',inp(a,3),inp(a,2),tup(a,inp(a,0)))
    d=DB.service_definition(a,(typ(a,'object'),typ(a,'service'),typ(a,'service'),typ(a,'proof-request')),
        (choice(a,inp(a,0),'object/node',recur,leaf),a.call('build/name',ref(a,0))),tup(a,ref(a,0),ref(a,1)),typ(a,'object'))
    def tree(n,s):
        v=a.call('object/leaf',a.symbol(s))
        for _ in range(n):v=a.call('object/node',v)
        return v
    calls=tuple(DB.service_task(a,anchor,d,(tree(n,s),d,base,anchor)) for n,s in ((3,'a'),(3,'b')))
    return root(a,anchor,calls),calls,d

class TraceServices(unittest.TestCase):
    def test_automatic_two_actual_sources_third_fresh_demand(self):
        a,m=arena();q,calls=simple(a);e=start(a,m,q)
        self.assertFalse(e.services.has_state());finish(e,'evidence_candidate')
        self.assertEqual(len(e.services.entries),1)
        self.assertEqual(len(e.services.uses),1)
        self.assertEqual(len(e.services.refusals),0)
        entry=next(iter(e.services.entries.values()))
        self.assertEqual(entry.args[3].args,tuple(e.tasks.memo[x] for x in calls[:2]))
        offer,r=e.services.uses[0].args
        self.assertIs(offer.args[0],calls[2]);self.assertIs(r,e.tasks.memo[calls[2]])
        self.assertEqual(len([z for z in e.events if z['status']=='service_contract_dependency_checked']),2)
        self.assertNotIn('build/literal',str(a.pack(entry.args[1])))
        self.assertIs(r.args[1].args[0].args[0],e.tasks.memo[calls[2].args[2].args[0]])
        self.assertFalse(e.learn.entries);self.assertFalse(e.growth.defs)
        with self.assertRaises(Invalid):C.replay(a,m,calls[2].args[0],r.args[2])
        with self.assertRaises(Invalid):SL.derive(a,m,r,r,e.tasks.memo)
        with self.assertRaises(Invalid):SL.derive(a,m,e.tasks.memo[calls[0]],e.tasks.memo[calls[1]],{})

    def test_three_step_return_trace_uses_fresh_scope_bound_lift_and_name(self):
        a,m=arena();q,calls=returning(a);e=finish(start(a,m,q),'evidence_candidate')
        used=[r for o,r in (u.args for u in e.services.uses) if o.args[0] is calls[2]]
        self.assertEqual(len(used),1)
        r=used[0];lift,name,last=r.args[1].args[0].args
        self.assertIs(last.args[0],C.return_request(a,calls[2].args[2].args[0],lift))
        self.assertIs(name.args[2],a.call('proof/task-dependency',lift))
        self.assertTrue(C.replay(a,m,last.args[0],last.args[2]))
        self.assertEqual(len([z for z in e.events if z['status']=='service_contract_dependency_checked' and z['offer']==a.pack(e.services.uses[0].args[0])]),3)

    def test_branch_mismatch_retains_first_checked_receipt_and_direct_route(self):
        a,m=arena();ps=proofs(a)
        d=DB.service_definition(a,(typ(a,'proof-request'),typ(a,'object'),typ(a,'proof-request')),
            (inp(a,0),choice(a,inp(a,1),'object/a',a.call('build/name',ref(a,0)),inp(a,2))),ref(a,1),typ(a,'receipt'))
        calls=tuple(DB.service_task(a,ps[0],d,(p,a.call('object/'+tag),ps[3])) for p,tag in zip(ps,('a','a','b')))
        e=finish(start(a,m,root(a,ps[0],calls)),'evidence_candidate')
        self.assertEqual(len(e.services.entries),1);self.assertEqual(len(e.services.refusals),1)
        self.assertIs(e.services.refusals[0].args[0],calls[2]);self.assertFalse(e.services.uses)
        r=e.tasks.memo[calls[2]];first,second=r.args[2].args[1].args
        self.assertIs(first,e.tasks.memo[ps[2]]);self.assertIs(second,e.tasks.memo[ps[3]])
        self.assertIs(r.args[1].args[0],second)
        self.assertNotIn(a.call('task/name',a.call('claim',first.args[0],first.args[1])),e.tasks.memo)

    def test_live_recursive_dependent_requests_and_reuse(self):
        a,m=arena();q,calls,d=recursive(a);e=finish(start(a,m,q),'evidence_candidate')
        self.assertTrue(any(r.args[0].args[1] is d for _,r in (v.args for v in e.services.uses)))
        for t in calls:
            r=e.tasks.memo[t];child,name=r.args[2].args[1].args
            self.assertTrue(DB.proper_data(a,t.args[2].args[0],child.args[0].args[2].args[0]))
            self.assertIs(name.args[2],a.call('proof/task-dependency',child))
        self.assertFalse(e.tasks.active)

    def test_growing_recursion_and_non_object_choice_refused(self):
        a,m=arena();anchor=proofs(a)[0]
        d=DB.service_definition(a,(typ(a,'object'),typ(a,'service'),typ(a,'proof-request')),
            (a.call('build/invoke',inp(a,2),inp(a,1),tup(a,a.call('build/record',a.symbol('object/node'),a.seq(inp(a,0))),inp(a,1),inp(a,2))),),ref(a,0),typ(a,'receipt'))
        q=DB.service_task(a,anchor,d,(a.call('object/leaf'),d,anchor))
        with self.assertRaises(Invalid):DB.next_request(a,m,q,(),{})
        e=finish(start(a,m,q),'unresolved');self.assertNotIn(q,e.tasks.memo)
        d=DB.service_definition(a,(typ(a,'object'),),(),choice(a,inp(a,0),'object/a',inp(a,0),inp(a,0)),typ(a,'object'))
        q=DB.service_task(a,anchor,d,(Q.const(a,True),))
        with self.assertRaises(Invalid):DB.certificate(a,m,q,(),{})

    def test_active_learned_wait_exact_resume_and_origin_tamper(self):
        a,m=arena();q,calls=simple(a);e=start(a,m,q)
        for _ in range(1000):
            if any(j.state.op=='worklet/service-contract' and j.waiting is not None for j in e.agenda.jobs.values()):break
            e.expand()
        else:self.fail('no active learned wait')
        a.m=None;wire=e.snapshot();taskwire=a.pack(q);a.m=m
        paid=m.paid;counts=dict(m.count);begin=len(e.events)
        finish(e,'evidence_candidate');a.m=None;final=e.snapshot()
        b,n=arena();b.m=None;other=Discovery.restore(b,n,b.unpack(taskwire),CONFIG,wire)
        n.paid=paid;n.count=collections.Counter(counts);b.m=n
        finish(other,'evidence_candidate');b.m=None
        self.assertEqual(other.snapshot(),final);self.assertEqual(n.paid,m.paid);self.assertEqual(n.count,m.count)
        self.assertEqual(other.events,e.events[begin:])
        book=e.services.snapshot();ex,entries,*tail=book.args
        k,entry=entries.args[0].args
        broken=a.call('definition/trace-service-origin',*entry.args[:3],a.seq(entry.args[3].args[0],entry.args[3].args[0]))
        bad=a.call('library/service-traces',ex,a.seq(a.seq(k,broken)),*tail)
        with self.assertRaises(Invalid):SL.Book.restore(a,m,CONFIG['library_cap'],bad,e.tasks.memo)

    def test_disabled_acquisition_does_not_change_checked_output(self):
        a,m=arena();q,_=simple(a)
        e=Discovery(a,m,q,dict(CONFIG,library_cap=0));e.initialize();finish(e,'evidence_candidate')
        self.assertFalse(e.services.has_state())
        a2,m2=arena();q2,_=simple(a2);e2=finish(start(a2,m2,q2),'evidence_candidate')
        self.assertEqual(a.pack(e.tasks.memo[q]),a2.pack(e2.tasks.memo[q2]))
