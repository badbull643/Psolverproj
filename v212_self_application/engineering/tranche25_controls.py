"""Bounded structural program construction controls, not discovery missions."""
import collections
import unittest
from tranche2_controls import arena,CONFIG
from tranche3_controls import start,finish
from tranche20_controls import lit,inp,ref,tup,typ,fixture as return_fixture
from tranche21_controls import root
from tranche24_controls import signature,fixture,variant
from psolve import dependent_build as DB, construction as GC, scoped_proof as C, proof_rules as Q
from psolve.discovery import Discovery
from psolve.program_kernel import Invalid

def want(a,ty):return a.call('synth/type',ty)
def hole(a,i,ty):return a.call('synth/hole',a.atom(i),ty)
def pair(a,*parts):return a.call('synth/tuple',a.seq(*parts))
def tag(a,name,*parts):return a.call('synth/tagged',a.symbol(name),a.seq(*parts))
def output(e,q):
    d,r=e.tasks.memo[q].args[1].args
    return d,r.args[1].args[0]

class ConstructionControls(unittest.TestCase):
    def test_shared_typed_hole_no_given_body(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False));x=a.atom('x')
        h=hole(a,0,typ(a,'atom'))
        q=GC.request(a,anchor,(typ(a,'atom'),),(x,),tag(a,'object/pair',h,h))
        e=finish(start(a,m,q),'evidence_candidate');d,v=output(e,q)
        self.assertIs(v,a.call('object/pair',x,x))
        self.assertEqual(len(d.args[1].args),0)
        self.assertNotIn(anchor,e.tasks.memo)
        with self.assertRaises(Invalid):e.tasks.value_proof(q)
        with self.assertRaises(Invalid):GC.matches(a,q,a.call('object/pair',x,a.atom('other')),e.tasks.memo)
        with self.assertRaises(Invalid):GC.parts(a,GC.request(a,anchor,(),(),pair(a,h,hole(a,0,typ(a,'symbol')))))
        with self.assertRaises(Invalid):GC.parts(a,GC.request(a,anchor,(),(),tag(a,'proof/step',h)))

    def proof_choice(self,a):
        anchor=C.task(a,Q.const(a,False))
        # Both tasks return True, but their requests differ.
        # Same scope required. Use a closed conjunction of true elementary propositions.
        wrong=C.task(a,Q.const(a,True))
        right=C.task(a,a.call('term/and',Q.const(a,True),Q.const(a,True)))
        q=GC.request(a,anchor,(typ(a,'proof-request'),)*2,(wrong,right),
            want(a,a.call('type/result-of',right,typ(a,'object'))))
        return anchor,wrong,right,q

    def test_exact_guard_alternatives_and_resume(self):
        a,m=arena();anchor,wrong,right,q=self.proof_choice(a);e=start(a,m,q)
        for _ in range(1000):
            if any(z['status']=='synthesis_candidate_bounded' for z in e.events):break
            e.expand()
        else:self.fail('no candidate evaluated')
        self.assertIn(wrong,e.tasks.memo);self.assertNotIn(right,e.tasks.memo)
        a.m=None;wire=e.snapshot();taskwire=a.pack(q);a.m=m
        paid=m.paid;counts=dict(m.count);begin=len(e.events)
        finish(e,'evidence_candidate');d,v=output(e,q)
        self.assertIs(v,e.tasks.memo[right]);self.assertIs(e.tasks.memo[right].args[1],e.tasks.memo[wrong].args[1])
        self.assertNotIn(anchor,e.tasks.memo)
        a.m=None;state=e.tasks.memo[q].args[2].args[1]
        self.assertEqual(state.args[4].args[0].args[1].atom,'guard')
        fake=a.call('worklet/synthesis',state.args[0],state.args[1],a.seq(),state.args[3],state.args[4])
        with self.assertRaises(Invalid):GC.restore_state(a,q,fake,e.tasks.memo)
        a.m=None;final=e.snapshot();a.m=m
        b,n=arena();b.m=None;other=Discovery.restore(b,n,b.unpack(taskwire),CONFIG,wire)
        n.paid=paid;n.count=collections.Counter(counts);b.m=n
        finish(other,'evidence_candidate');b.m=None
        self.assertEqual(other.snapshot(),final);self.assertEqual(n.paid,m.paid)
        self.assertEqual(n.count,m.count);self.assertEqual(other.events,e.events[begin:])

    def test_composition_two_calls_and_exact_cse(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False))
        ty=typ(a,'type');s1=signature(a,(typ(a,'symbol'),typ(a,'object')),ty)
        d1=DB.service_definition(a,s1.args[0].args,(),a.call('build/type',inp(a,0),inp(a,1)),ty)
        out=a.call('type/tagged',a.symbol('object/typebox'),a.seq(ty))
        s2=signature(a,(ty,),out)
        d2=DB.service_definition(a,(ty,),(),a.call('build/record',a.symbol('object/typebox'),a.seq(inp(a,0))),out)
        h=hole(a,0,a.call('type/service-result',s2))
        args=(d1,d2,a.symbol('type/tuple'),a.seq(a.seq(typ(a,'atom'))))
        q=GC.request(a,anchor,(s1,s2,typ(a,'symbol'),typ(a,'object')),args,pair(a,h,h))
        e=finish(start(a,m,q),'evidence_candidate');d,v=output(e,q)
        self.assertIs(v.args[0],v.args[1]);self.assertEqual(len(d.args[1].args),2)
        type_request=DB.service_task(a,anchor,d1,args[2:])
        self.assertIn(type_request,e.tasks.memo)
        new_type=e.tasks.memo[type_request].args[1].args[0]
        self.assertIs(v.args[0],e.tasks.memo[DB.service_task(a,anchor,d2,(new_type,))])

    def test_reuse_prior_synthesized_name_on_new_input(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False));ty=typ(a,'atom')
        out=a.call('type/tagged',a.symbol('object/box'),a.seq(ty))
        q1=GC.request(a,anchor,(ty,),(a.atom('first'),),tag(a,'object/box',want(a,ty)))
        sig=signature(a,(typ(a,'proof-request'),ty),out)
        q2=GC.request(a,anchor,(ty,),(a.atom('fresh'),),want(a,a.call('type/service-result',sig)))
        e=finish(start(a,m,root(a,anchor,(q1,q2))),'evidence_candidate')
        d1,_=output(e,q1);d2,receipt=output(e,q2)
        fresh=DB.service_task(a,anchor,d1,(anchor,a.atom('fresh')))
        self.assertIs(receipt,e.tasks.memo[fresh])
        self.assertIs(receipt.args[1].args[0],a.call('object/box',a.atom('fresh')))
        origin=a.call('synth/checked-task-name',q1,d1)
        self.assertIn(origin,e.tasks.memo[q2].args[2].args[1].args[1].args)
        from psolve import operation_algebra as A
        self.assertIs(A.from_origin(a,origin,e.tasks.memo).args[3],d1)
        with self.assertRaises(Invalid):A.from_origin(a,origin,{})
        self.assertEqual(len(d2.args[1].args),1)

    def test_reuse_acquired_trace_as_callable_grammar(self):
        a,m=arena();anchor,d,boxed,values,calls=fixture(a)
        sig=signature(a,(typ(a,'proof-request'),variant(a)),boxed)
        q=GC.request(a,anchor,(variant(a),),(values[3],),want(a,a.call('type/service-result',sig)))
        e=finish(start(a,m,root(a,anchor,(*calls[:2],q))),'evidence_candidate')
        _,r=output(e,q);entry=next(iter(e.services.entries.values()))
        self.assertIs(r,e.tasks.memo[DB.service_task(a,anchor,entry.args[1],(anchor,values[3]))])
        self.assertIs(r.args[1].args[0],a.call('object/box',values[3]))
        self.assertNotIn(calls[3],e.tasks.memo)

    def test_nested_synthesis_constructed_by_service(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False));ty=typ(a,'atom')
        pat=tag(a,'object/new',want(a,ty));ts=a.seq(ty);vs=a.seq(a.atom('inside'))
        need=a.call('build/synthesize',inp(a,0),inp(a,1),inp(a,2),inp(a,3))
        d=DB.service_definition(a,(typ(a,'proof-request'),typ(a,'object'),typ(a,'object'),typ(a,'object')),(need,),ref(a,0),typ(a,'receipt'))
        q=DB.service_task(a,anchor,d,(anchor,ts,vs,pat))
        e=finish(start(a,m,q),'evidence_candidate');inner=GC.request(a,anchor,ts.args,vs.args,pat)
        self.assertIs(e.tasks.memo[q].args[1].args[0],e.tasks.memo[inner])
        self.assertIs(output(e,inner)[1],a.call('object/new',vs.args[0]))
        self.assertNotIn(anchor,e.tasks.memo)
        with self.assertRaises(Invalid):DB.scope_request(a,anchor,a.call('task/synthesize'))

    def test_actual_dependent_return_uses_generated_definition(self):
        a,m=arena();anchor,lift,ret=return_fixture(a)
        e=Discovery(a,m,ret,dict(CONFIG,construction_search=True));e.initialize();finish(e)
        self.assertTrue(C.replay(a,m,ret,e.certificate))
        self.assertIn(GC.return_demand(a,ret),e.tasks.memo)
        self.assertTrue(any(z['status']=='synthesized_return_generated' for z in e.events))
        self.assertTrue(any(z['status']=='synthesis_definition_checked' for z in e.events))
        self.assertIn(C.return_request(a,ret,e.tasks.memo[lift]),e.tasks.memo)

    def test_target_identity_not_a_search_terminal(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False));target=C.task(a,Q.const(a,True))
        q=GC.request(a,anchor,(),(),want(a,a.call('type/result-of',target,typ(a,'object'))))
        e=start(a,m,q)
        finish(e,'unresolved')
        self.assertNotIn(target,e.tasks.memo);self.assertNotIn(q,e.tasks.memo)
        self.assertFalse(e.tasks.active)

if __name__=='__main__':unittest.main()
