"""Exposed structural type/grammar controls; no mathematical discovery cases."""
import collections
import unittest
from tranche2_controls import arena,CONFIG
from tranche3_controls import start,finish
from tranche20_controls import lit,inp,ref,pr,tup,typ
from tranche21_controls import root
from psolve import dependent_build as DB, service_learning as SL, scoped_proof as C, proof_rules as Q
from psolve.discovery import Discovery
from psolve.program_kernel import Invalid


def signature(a,types,out,relation=False):
    return a.call('type/relation' if relation else 'type/callable',a.seq(*types),out)


def variant(a):return a.call('type/variant',a.seq(typ(a,'atom'),typ(a,'symbol')))


def fixture(a):
    anchor=C.task(a,Q.const(a,False))
    v=variant(a)
    boxed=a.call('type/tagged',a.symbol('object/box'),a.seq(v))
    d=DB.service_definition(a,(v,),(),a.call('build/record',a.symbol('object/box'),a.seq(inp(a,0))),boxed)
    values=(a.symbol('first'),a.atom('second'),a.symbol('third'),a.atom('fourth'))
    calls=tuple(DB.service_task(a,anchor,d,(x,)) for x in values)
    return anchor,d,boxed,values,calls


def learning_plan(a):
    anchor,d,boxed,values,calls=fixture(a)
    ty=typ(a,'receipt')
    ld=DB.service_definition(a,(ty,ty),(),a.call('build/learn-service',inp(a,0),inp(a,1)),typ(a,'object'))
    ls=signature(a,(ty,ty),typ(a,'object'))
    s=signature(a,(typ(a,'proof-request'),variant(a)),boxed)
    read=a.call('build/typed-value',ref(a,3),lit(a,a.call('type/service-result',ls)))
    learn=a.call('build/typed-invoke',lit(a,anchor),lit(a,ld),tup(a,ref(a,0),ref(a,1)),lit(a,ls))
    call=a.call('build/typed-invoke',lit(a,anchor),pr(a,read,1),tup(a,lit(a,anchor),lit(a,values[3])),lit(a,s))
    output=a.call('build/typed-value',ref(a,4),lit(a,a.call('type/service-result',s)))
    q=a.call('task/build',anchor,a.seq(*(lit(a,t) for t in calls[:3]),learn,call),tup(a,read,output))
    return q,anchor,d,values,calls


class TypedGrammarControls(unittest.TestCase):
    def test_automatic_pure_constructor_acquisition_and_reuse(self):
        a,m=arena();anchor,d,boxed,values,calls=fixture(a)
        e=start(a,m,root(a,anchor,calls[:3]))
        self.assertFalse(e.services.has_state());finish(e,'evidence_candidate')
        self.assertEqual(len(e.services.entries),1)
        entry=next(iter(e.services.entries.values()))
        self.assertEqual(entry.args[3].args,tuple(e.tasks.memo[t] for t in calls[:2]))
        self.assertEqual(len(e.services.uses),1)
        self.assertIs(e.services.uses[0].args[1],e.tasks.memo[calls[2]])
        for t,x in zip(calls[:3],values):
            self.assertIs(e.tasks.memo[t].args[1].args[0],a.call('object/box',x))
        self.assertFalse(e.learn.entries);self.assertFalse(e.growth.defs)
        self.assertNotIn(anchor,e.tasks.memo)

    def test_endogenous_name_invoked_as_fresh_checked_child(self):
        a,m=arena();q,anchor,d,values,calls=learning_plan(a)
        e=finish(start(a,m,q),'evidence_candidate')
        entry,result=e.tasks.memo[q].args[1].args[0].args
        self.assertIs(entry,next(iter(e.services.entries.values())))
        fresh=DB.service_task(a,anchor,entry.args[1],(anchor,values[3]))
        self.assertIn(fresh,e.tasks.memo);self.assertNotIn(calls[3],e.tasks.memo)
        self.assertIs(result,a.call('object/box',values[3]))
        self.assertIs(e.tasks.memo[fresh].args[1].args[0],result)
        self.assertNotIn(anchor,e.tasks.memo)
        with self.assertRaises(Invalid):e.tasks.value_proof(fresh)

    def test_callable_relation_constructs_request_not_truth(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False));goal=Q.const(a,True)
        ts=(typ(a,'object'),typ(a,'proof-request'));ot=typ(a,'proof-request')
        rel=DB.service_definition(a,ts,(),a.call('build/proof-request',inp(a,0),inp(a,1)),ot)
        sig=signature(a,ts,ot,True)
        read=a.call('build/typed-value',ref(a,0),lit(a,a.call('type/service-result',sig)))
        call=a.call('build/typed-invoke',inp(a,0),inp(a,1),tup(a,inp(a,2),inp(a,0)),lit(a,sig))
        outer=DB.service_definition(a,(typ(a,'proof-request'),sig,typ(a,'object')),(call,read),ref(a,1),typ(a,'receipt'))
        q=DB.service_task(a,anchor,outer,(anchor,rel,goal));e=finish(start(a,m,q),'evidence_candidate')
        p=C.task(a,goal)
        self.assertIs(e.tasks.memo[q].args[1].args[0],e.tasks.memo[p])
        self.assertNotIn(anchor,e.tasks.memo)
        self.assertTrue(C.replay(a,m,p,e.tasks.memo[p].args[2]))
        with self.assertRaises(Invalid):e.tasks.value_proof(q)

    def test_dynamic_type_and_record_constructor(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False))
        type_d=DB.service_definition(a,(typ(a,'symbol'),typ(a,'object')),(),
            a.call('build/type',inp(a,0),inp(a,1)),typ(a,'type'))
        ty=a.call('type/tagged',a.symbol('object/new'),a.seq(typ(a,'atom'),typ(a,'symbol')))
        q=DB.service_task(a,anchor,type_d,(a.symbol('type/tagged'),a.seq(*ty.args)))
        rec_d=DB.service_definition(a,(typ(a,'symbol'),typ(a,'object')),(),
            a.call('build/record-from',inp(a,0),inp(a,1)),ty)
        sig=signature(a,(typ(a,'symbol'),typ(a,'object')),ty)
        rec=DB.service_task(a,anchor,rec_d,(a.symbol('object/new'),a.seq(a.atom('a'),a.symbol('b'))))
        e=finish(start(a,m,root(a,anchor,(q,rec))),'evidence_candidate')
        self.assertIs(e.tasks.memo[q].args[1].args[0],ty)
        DB.typecheck(a,m,a.call('type/service-result',sig),e.tasks.memo[rec],e.tasks.memo)
        self.assertIs(e.tasks.memo[rec].args[1].args[0],a.call('object/new',a.atom('a'),a.symbol('b')))

    def test_type_and_receipt_guards(self):
        a,m=arena();anchor,d,boxed,values,calls=fixture(a)
        sig=signature(a,(variant(a),),boxed)
        wrong=signature(a,(typ(a,'atom'),),boxed)
        with self.assertRaises(Invalid):DB.typecheck(a,m,wrong,d,{})
        with self.assertRaises(Invalid):DB.type_shape(a,signature(a,(typ(a,'atom'),),typ(a,'atom'),True))
        with self.assertRaises(Invalid):DB.type_shape(a,a.call('type/service-result',typ(a,'object')))
        with self.assertRaises(Invalid):DB.parts(a,DB.service_task(a,anchor,d,(a.seq(),)))
        e=finish(start(a,m,calls[0]),'evidence_candidate')
        ty=a.call('type/service-result',sig)
        fake=a.call('task/result',calls[0],e.tasks.memo[calls[0]].args[1],a.atom(None))
        with self.assertRaises(Invalid):DB.typecheck(a,m,ty,fake,e.tasks.memo)
        with self.assertRaises(Invalid):DB.resolve(a,m,a.call('build/typed-value',lit(a,fake),lit(a,ty)),(),e.tasks.memo)
        with self.assertRaises(Invalid):SL.derive(a,m,e.tasks.memo[calls[0]],e.tasks.memo[calls[0]],e.tasks.memo)
        with self.assertRaises(Invalid):DB.resolve(a,m,a.call('build/record-from',lit(a,a.symbol('proof/step')),lit(a,a.seq())),(),{})
        with self.assertRaises(Invalid):DB.resolve(a,m,a.call('build/type',lit(a,a.symbol('type/native')),lit(a,a.seq())),(),{})

    def test_one_dependency_typed_trace_and_no_copied_literals(self):
        a,m=arena();anchor,d,boxed,values,calls=fixture(a)
        sig=signature(a,(variant(a),),boxed);rty=a.call('type/service-request',sig)
        d2=DB.service_definition(a,(rty,),(inp(a,0),),ref(a,0),a.call('type/service-result',sig))
        calls2=tuple(DB.service_task(a,anchor,d2,(q,)) for q in calls[:3])
        e=finish(start(a,m,root(a,anchor,calls2)),'evidence_candidate')
        self.assertEqual(len(e.services.entries),2)
        self.assertEqual(len(e.services.uses),2)
        for q,x in zip(calls2,calls):self.assertIs(e.tasks.memo[q].args[1].args[0],e.tasks.memo[x])
        # A constant not supplied through any input/checked register
        # cannot be inferred just because it appears in both outputs.
        d3=DB.service_definition(a,(variant(a),),(),lit(a,a.symbol('unexplained')),typ(a,'symbol'))
        ds=tuple(DB.service_task(a,anchor,d3,(x,)) for x in values[:2])
        other=finish(start(a,m,root(a,anchor,ds)),'evidence_candidate')
        self.assertFalse(other.services.entries)

    def test_precedent_mismatch_keeps_direct_constructor(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False))
        shape=lambda tag:a.call('type/tagged',a.symbol(tag),a.seq(typ(a,'atom')))
        ty=a.call('type/variant',a.seq(shape('object/a'),shape('object/b')))
        yes=a.call('build/record',a.symbol('object/yes'),a.seq(pr(a,inp(a,0),0)))
        no=a.call('build/record',a.symbol('object/no'),a.seq(pr(a,inp(a,0),0)))
        d=DB.service_definition(a,(ty,),(),a.call('build/choose-tag',inp(a,0),a.symbol('object/a'),yes,no),typ(a,'object'))
        inputs=(a.call('object/a',a.atom('x')),a.call('object/a',a.atom('y')),a.call('object/b',a.atom('z')))
        qs=tuple(DB.service_task(a,anchor,d,(x,)) for x in inputs)
        e=finish(start(a,m,root(a,anchor,qs)),'evidence_candidate')
        self.assertEqual(len(e.services.entries),1)
        self.assertFalse(e.services.uses)
        self.assertIs(e.tasks.memo[qs[2]].args[1].args[0],a.call('object/no',a.atom('z')))

    def test_dependent_result_type_distinguishes_equal_outputs(self):
        a,m=arena();anchor,d,boxed,values,calls=fixture(a)
        # Different checked request identities can return exactly the same
        # B value; equal output is not receipt substitution.
        identity=DB.service_definition(a,(variant(a),),(),lit(a,a.symbol('same')),typ(a,'symbol'))
        s0,s1=(DB.service_task(a,anchor,identity,(x,)) for x in values[:2])
        e=finish(start(a,m,root(a,anchor,(s0,s1))),'evidence_candidate')
        r0,r1=(e.tasks.memo[q] for q in (s0,s1))
        self.assertIs(r0.args[1],r1.args[1])
        # Construct a type parameterized by the exact target request.
        ty=DB.resolve(a,m,a.call('build/type',lit(a,a.symbol('type/result-of')),
            tup(a,lit(a,s0),lit(a,typ(a,'object')))),(),e.tasks.memo)
        DB.typecheck(a,m,ty,r0,e.tasks.memo)
        with self.assertRaises(Invalid):DB.typecheck(a,m,ty,r1,e.tasks.memo)
        self.assertIs(DB.resolve(a,m,a.call('build/typed-value',lit(a,r0),lit(a,ty)),(),e.tasks.memo),r0.args[1])
        with self.assertRaises(Invalid):DB.resolve(a,m,a.call('build/typed-value',lit(a,r1),lit(a,ty)),(),e.tasks.memo)

    def test_exact_resume_after_acquisition_and_before_named_invocation(self):
        a,m=arena();q,anchor,d,values,calls=learning_plan(a)
        e=start(a,m,q)
        for _ in range(1000):
            if e.services.entries and calls[2] not in e.tasks.memo:break
            e.expand()
        else:self.fail('no observed acquisition checkpoint')
        a.m=None;wire=e.snapshot();taskwire=a.pack(q);a.m=m
        paid=m.paid;counts=dict(m.count);begin=len(e.events)
        finish(e,'evidence_candidate');a.m=None;final=e.snapshot();a.m=m
        b,n=arena();b.m=None;other=Discovery.restore(b,n,b.unpack(taskwire),CONFIG,wire)
        n.paid=paid;n.count=collections.Counter(counts);b.m=n
        finish(other,'evidence_candidate');b.m=None
        self.assertEqual(other.snapshot(),final);self.assertEqual(n.paid,m.paid)
        self.assertEqual(n.count,m.count);self.assertEqual(other.events,e.events[begin:])

if __name__=='__main__':unittest.main()
