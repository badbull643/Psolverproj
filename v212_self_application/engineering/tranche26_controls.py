"""CP26 operation algebra: all B kinds, real requests, guards and provenance.
Exposed structural engineering controls only; no mathematical discovery.
"""
import collections
import unittest
from tranche2_controls import arena,CONFIG
from tranche3_controls import start,finish
from tranche20_controls import lit,inp,ref,pr,tup,typ,fixture as return_fixture
from tranche21_controls import root
from tranche25_controls import want,output
from psolve import base_objects as O,dependent_build as DB,construction as GC,operation_algebra as A,scoped_proof as C,proof_rules as Q
from psolve.discovery import Discovery
from psolve.program_kernel import Invalid

def invoke(a,anchor,code,*args):
    return DB.service_task(a,anchor,A.core(a,code).args[3],args)
def value(e,q):
    return e.tasks.memo[q].args[1].args[0]
def src(a,i):return a.call('synth/source',a.atom(i))
def obs(a,code,*args):return a.call('synth/observes',a.symbol(code),a.seq(*args))
def bobs(a,code,*args):return a.call('build/b-observe',a.symbol(code),a.seq(*args))
def oval(a,x):return a.call('build/observed-value',x)
def opcall(a,anchor,desc,*args):return a.call('build/operation-call',anchor,desc,tup(a,*args))

class OperationAlgebraControls(unittest.TestCase):
    def test_all_eight_B_kinds_and_engine_objects(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False));truth=C.task(a,Q.const(a,True))
        e0=finish(start(a,m,truth))
        state=a.unpack(e0.snapshot());proof=e0.certificate
        x=a.atom('x');y=a.symbol('y')
        objects=(x,y,a.call('term/add',a.atom(2),a.atom(3)),a.seq(x,y),
                 a.make('list',(x,y)),a.make('set',(x,y)),a.datum({'x':1}),a.make('pair',(x,y)),
                 truth,proof,e0.tasks.memo[truth],A.core(a,'inspect'),A.core(a,'count').args[3],
                 state,typ(a,'object'))
        self.assertEqual({x.kind for x in objects},{'atom','symbol','apply','tuple','list','set','record','pair'})
        for obj in objects:
            qs=(invoke(a,anchor,'inspect',obj),invoke(a,anchor,'count',obj),
                invoke(a,anchor,'compare',obj,obj),invoke(a,anchor,'name',obj),invoke(a,anchor,'reify',obj))
            e=finish(start(a,m,root(a,anchor,qs)),'evidence_candidate')
            v=A.checked_observation(a,value(e,qs[0]),'inspect',e.tasks.memo)
            self.assertIs(v,a.call('object/b-node',a.symbol(obj.kind),a.atom(obj.atom),a.seq(*obj.children)))
            self.assertIs(value(e,qs[1]).args[2],a.atom(len(obj.children)))
            self.assertIs(value(e,qs[2]).args[2],a.atom(True))
            self.assertIs(value(e,qs[3]).args[2],a.call('object/b-name',obj))
            self.assertIs(value(e,qs[4]).args[2],a.call('object/b-reified',obj))
            self.assertNotIn(anchor,e.tasks.memo)
            with self.assertRaises(Invalid):e.tasks.value_proof(qs[0])

    def test_one_step_combine_collect_group_restrict_cancel(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False));x=anchor;y=a.call('definition/example',a.symbol('d'));k=a.call('task/key')
        pair=a.make('pair',(x,y));q=(invoke(a,anchor,'combine',x,y),invoke(a,anchor,'collect',a.seq(x),y),
            invoke(a,anchor,'group',k,x,k,y),invoke(a,anchor,'cancel',pair,x),invoke(a,anchor,'restrict',pair,a.seq(a.atom(1))),
            invoke(a,anchor,'separate',pair,a.atom(0)))
        e=finish(start(a,m,root(a,anchor,q)),'evidence_candidate')
        expected=(pair,a.seq(x,y),a.call('object/b-group',k,a.seq(x,y)),y,a.seq(y),x)
        for t,v in zip(q,expected):self.assertIs(value(e,t).args[2],v)
        self.assertNotIn(anchor,e.tasks.memo)
        for code,args in (('group',(x,x,y,y)),('cancel',(pair,k)),('restrict',(pair,a.seq(a.atom(0),a.atom(0)))),('separate',(x,a.atom(99)))):
            with self.assertRaises(Invalid):A.observe(a,code,args)
        foreign=O.Arena().atom('same')
        with self.assertRaises(Invalid):A.observe(a,'compare',(x,foreign))

    def test_transform_reverse_on_real_task_keeps_proof_boundary(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False));target=C.task(a,Q.const(a,True))
        # Same tag, new goal, only data. Input proof is never certified by edit.
        before=anchor;i=a.atom(1);new=target.args[0]
        p=obs(a,'reverse',obs(a,'transform',src(a,1),src(a,2),src(a,3)))
        q=GC.request(a,anchor,(typ(a,'object'),typ(a,'b-index'),typ(a,'object')),(before,i,new),p)
        e=finish(start(a,m,q),'evidence_candidate');d,v=output(e,q)
        self.assertIs(v.args[2],before)
        edit=v.args[1].args[0];self.assertIs(edit.args[2],target)
        self.assertIn(invoke(a,anchor,'transform',before,i,new),e.tasks.memo)
        self.assertIn(invoke(a,anchor,'reverse',edit),e.tasks.memo)
        self.assertEqual(len(d.args[1].args),2)
        self.assertNotIn(anchor,e.tasks.memo);self.assertNotIn(target,e.tasks.memo)
        forged=a.call('object/b-observation',edit.args[0],edit.args[1],before)
        with self.assertRaises(Invalid):A.checked_observation(a,forged,'transform',e.tasks.memo)
        with self.assertRaises(Invalid):e.tasks.value_proof(q)

    def test_core_and_acquired_same_descriptor_invocation(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False));x=a.call('task/sample',a.atom('first'));y=a.call('proof/sample',a.atom('second'))
        # No program supplied. Demand a checked structural inspection.
        q1=GC.request(a,anchor,(typ(a,'object'),),(x,),obs(a,'inspect',src(a,1)))
        sig=a.call('type/callable',a.seq(typ(a,'proof-request'),typ(a,'object')),A.observation_type(a,'inspect'))
        q2=GC.request(a,anchor,(typ(a,'object'),),(y,),want(a,a.call('type/service-result',sig)))
        e=finish(start(a,m,root(a,anchor,(q1,q2))),'evidence_candidate')
        d1,_=output(e,q1);_,r=output(e,q2)
        self.assertIs(r,e.tasks.memo[DB.service_task(a,anchor,d1,(anchor,y))])
        self.assertIs(r.args[1].args[0].args[1].args[0],y)
        desc=A.from_receipt(a,e.tasks.memo[q1],e.tasks.memo)
        self.assertIs(desc.args[3],d1)
        self.assertIs(A.descriptor(a,desc,e.tasks.memo)[0],sig)
        with self.assertRaises(Invalid):A.descriptor(a,desc,{})
        # No forged 'core' marker can authorize a different definition.
        core=A.core(a,'inspect')
        forged=a.call('object/operation',*core.args[:3],d1,*core.args[4:])
        with self.assertRaises(Invalid):A.descriptor(a,forged,e.tasks.memo)

    def test_operation_catalogue_is_engine_readable_and_dynamic_call(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False));x=a.call('strategy/example',a.atom('policy'))
        catalogue=DB.service_definition(a,(),(),a.call('build/operation-catalogue'),typ(a,'b-vector'))
        q0=DB.service_task(a,anchor,catalogue,())
        # Explicit B child index is data, not a native callback or supplied body.
        index=tuple(A.SPECS).index('count');catalog=pr(a,pr(a,ref(a,0),1),0)
        desc=oval(a,bobs(a,'separate',catalog,lit(a,a.atom(index))))
        q=a.call('task/build',anchor,a.seq(lit(a,q0),opcall(a,lit(a,anchor),desc,lit(a,x))),ref(a,1))
        e=finish(start(a,m,q),'evidence_candidate')
        self.assertEqual(len(value(e,q0).args),len(A.SPECS))
        expected=invoke(a,anchor,'count',x)
        self.assertIn(expected,e.tasks.memo)
        self.assertIs(value(e,expected).args[2],a.atom(len(x.children)))
        self.assertFalse(e.learn.entries);self.assertFalse(e.growth.defs)

    def test_synthesis_acquired_descriptor_as_explicit_input(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False));x=a.atom('a');y=a.call('task/other',a.atom('b'))
        q1=GC.request(a,anchor,(typ(a,'object'),),(x,),obs(a,'name',src(a,1)))
        descriptor=a.call('build/operation-of',ref(a,0))
        call=opcall(a,lit(a,anchor),descriptor,lit(a,anchor),lit(a,y))
        q=a.call('task/build',anchor,a.seq(lit(a,q1),call),ref(a,1))
        e=finish(start(a,m,q),'evidence_candidate');d,_=output(e,q1)
        fresh=DB.service_task(a,anchor,d,(anchor,y))
        self.assertIn(fresh,e.tasks.memo)
        self.assertIs(value(e,fresh).args[2],a.call('object/b-name',y))
        self.assertNotIn(anchor,e.tasks.memo)

    def test_compose_and_repeat_create_live_definitions(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False));x=a.call('task/input',a.atom('x'))
        # Endomorphic structural constructor: returns B objects, not math.
        ty=typ(a,'object');d=DB.service_definition(a,(ty,),(),a.call('build/record',a.symbol('object/wrap'),a.seq(inp(a,0))),ty)
        qs=(invoke(a,anchor,'compose',d,d),invoke(a,anchor,'repeat',d))
        def constructed(i):return oval(a,pr(a,pr(a,ref(a,i),1),0))
        calls=tuple(a.call('build/invoke',lit(a,anchor),constructed(i),tup(a,lit(a,anchor),lit(a,x))) for i in (0,1))
        q=a.call('task/build',anchor,a.seq(*(lit(a,z) for z in qs),*calls),tup(a,ref(a,2),ref(a,3)))
        e=finish(start(a,m,q),'evidence_candidate')
        new=value(e,qs[0]).args[2]
        self.assertIs(new,value(e,qs[1]).args[2])
        first=DB.service_task(a,anchor,d,(x,));second=DB.service_task(a,anchor,d,(a.call('object/wrap',x),))
        self.assertIn(first,e.tasks.memo);self.assertIn(second,e.tasks.memo)
        self.assertIs(value(e,DB.service_task(a,anchor,new,(anchor,x))),a.call('object/wrap',a.call('object/wrap',x)))
        with self.assertRaises(Invalid):A.observe(a,'repeat',(A.core(a,'inspect').args[3],))

    def test_abstract_checked_build_creates_fresh_service(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False));truth=C.task(a,Q.const(a,True))
        inner=a.call('task/build',anchor,a.seq(lit(a,truth)),ref(a,0))
        abstraction=opcall(a,lit(a,anchor),lit(a,A.core(a,'abstract')),ref(a,0),lit(a,typ(a,'receipt')))
        q=a.call('task/build',anchor,a.seq(lit(a,inner),abstraction),ref(a,1))
        e=finish(start(a,m,q),'evidence_candidate')
        aq=invoke(a,anchor,'abstract',e.tasks.memo[inner],typ(a,'receipt'))
        d=value(e,aq).args[2];self.assertIs(d,DB.abstract_plan(a,inner,typ(a,'receipt')).args[1])
        self.assertIn(truth,e.tasks.memo)
        with self.assertRaises(Invalid):A.observe(a,'abstract',(e.tasks.memo[inner],typ(a,'receipt')),{})

    def test_general_B_descent_in_recursive_service(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False));x=a.datum({'key':('v',)})
        ty=typ(a,'object');base=DB.service_definition(a,(ty,),(),inp(a,0),ty)
        arity=oval(a,bobs(a,'count',inp(a,0)))
        child=oval(a,bobs(a,'separate',inp(a,0),lit(a,a.atom(0))))
        leaf=a.call('build/invoke',inp(a,3),inp(a,2),tup(a,inp(a,0)))
        descend=a.call('build/invoke',inp(a,3),inp(a,1),tup(a,child,inp(a,1),inp(a,2),inp(a,3)))
        definition=DB.service_definition(a,(ty,typ(a,'service'),typ(a,'service'),typ(a,'proof-request')),
            (a.call('build/choose-identical',arity,lit(a,a.atom(0)),leaf,descend),),ref(a,0),typ(a,'receipt'))
        q=DB.service_task(a,anchor,definition,(x,definition,base,anchor))
        e=finish(start(a,m,q),'evidence_candidate')
        sub=DB.service_task(a,anchor,definition,(x.children[0],definition,base,anchor))
        self.assertIn(sub,e.tasks.memo);self.assertTrue(DB.proper_data(a,x,x.children[0]))
        self.assertNotIn(anchor,e.tasks.memo)
        self.assertFalse(DB.proper_data(a,x,x));self.assertFalse(DB.proper_data(a,x,anchor))

    def test_core_request_and_operation_signature_guards(self):
        a,m=arena();anchor=C.task(a,Q.const(a,False));truth=C.task(a,Q.const(a,True))
        q=invoke(a,anchor,'request',truth);e=finish(start(a,m,q),'evidence_candidate')
        self.assertIs(value(e,q),e.tasks.memo[truth]);self.assertNotIn(anchor,e.tasks.memo)
        op=A.core(a,'inspect');sig=op.args[2];bad=A.core(a,'count')
        ot=a.call('type/operation-of',sig)
        DB.typecheck(a,m,ot,op,e.tasks.memo)
        with self.assertRaises(Invalid):DB.typecheck(a,m,ot,bad,e.tasks.memo)
        # First-class descriptor input participates in signature-directed construction.
        target=GC.request(a,anchor,(ot,typ(a,'object')),(op,truth),want(a,a.call('type/service-result',sig)))
        f=finish(start(a,m,target),'evidence_candidate');_,record=output(f,target)
        self.assertIs(record,f.tasks.memo[record.args[0]]);self.assertIs(record.args[0].args[1],op.args[3])
        self.assertNotIn(anchor,f.tasks.memo)

    def test_actual_return_core_name_and_exact_resume(self):
        a,m=arena();anchor,lift,ret=return_fixture(a)
        cfg=dict(CONFIG,construction_search=True)
        e=Discovery(a,m,ret,cfg);e.initialize()
        for _ in range(1000):
            if any(j.waiting is not None and j.waiting.op=='task/service' and j.waiting.args[1] is A.core(a,'checked-name').args[3] for j in e.agenda.jobs.values()):break
            e.expand()
        else:self.fail('no checked-name wait')
        a.m=None;wire=e.snapshot();taskwire=a.pack(ret);a.m=m
        paid=m.paid;counts=dict(m.count);begin=len(e.events)
        finish(e);a.m=None;self.assertIn(invoke(a,anchor,'checked-name',e.tasks.memo[lift]),e.tasks.memo)
        a.m=None;final=e.snapshot();a.m=m
        b,n=arena();b.m=None;other=Discovery.restore(b,n,b.unpack(taskwire),cfg,wire)
        n.paid=paid;n.count=collections.Counter(counts);b.m=n
        finish(other);b.m=None
        self.assertEqual(other.snapshot(),final);self.assertEqual(n.paid,m.paid)
        self.assertEqual(n.count,m.count);self.assertEqual(other.events,e.events[begin:])
        self.assertTrue(C.replay(a,m,ret,e.certificate))

if __name__=='__main__':unittest.main()
