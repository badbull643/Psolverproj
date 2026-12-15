"""V126 reusable procedure construction, composition, portability and ablation."""
import copy,json,unittest
from unittest.mock import patch
from psolve import procedures as V, proofopt as P, terms as T, reasoning as R, obligations as O, synthesis as Y, lemmas as L, equivalence as E, spaces as S, scoped as C
from test_proofopt import joint_state,named_n
from psolve.evaluate import witness_term

def ctx(ts,typed=True):
    return O.FactContext(tuple(ts),L.symbols(tuple(ts)) if typed else ())

def transitivity():
    a,b,c=map(T.var,'abc')
    return L.prove((a<=b,b<=c),a<=c)

def mixed_source(names='abc',label='training'):
    a,b,c=map(T.var,names);context=ctx((T.named(label,a<=b),b<=c))
    cert=L.discover((a<=b,b<=c),a<=c)
    return O.Program(context,(O.Step('unname',0,(),(0,)),O.Step('algebra',2,(a<=c,L.canonical(cert.to_data())),(2,1))),3)

def rewrite_source():
    a,b=map(T.var,'ab');context=ctx((a+0<=b,))
    _,st=E.make_rewrite(context.numeric_symbols,context.assumptions,0,(0,),a+0==a,(),E.Certificate(()))
    return O.Program(context,(st,),1)

def upper_source(bound=7,size=2,names=('S','a'),label='training'):
    s,a=map(T.var,names)
    body=T.named(label,T.forall(a,s,a<=bound)&T.wrap(True))
    return O.UpperBoundObligation.create(names[0],T.subsets(T.integers(1,None),size),body)

def bound_program():
    c=upper_source()
    q=Y.synthesize(Y.Goal(c),{},max_depth=3)
    assert q.certificate.verify(c,{}) and len(q.program.steps)==3
    return q.program

def joint_source():
    c,g,s,path,ts=joint_state()
    report=P.optimize(P.from_snapshot(s.scope.snapshot()),ts)
    assert report['score']==5
    return report['bundle']

def composition():
    a,b,c=map(T.var,'abc');context=ctx((T.named('training conjunction',(a<=b)&(b<=c)),))
    pieces=[]
    for side in (0,1):
        prog=O.Program(context,(O.Step('unname',0,(),(0,)),O.Step('conjunct',1,(side,),(1,))),2)
        pieces.append(V.from_program(prog)[0])
    trans=V.from_program(transitivity())[0]
    p=V.compose(1,((pieces[0],(0,)),(pieces[1],(0,)),(trans,(1,2))),(3,))
    return p,pieces,trans

def target_for(case):
    a=case.get('symbols',[])
    ts=tuple(map(T.var,a))
    family,layout=case['family'],case.get('layout','')
    if family=='mixed':
        p,q,r=ts[:3]
        if layout=='compound':p,q,r=p+2,q*2,r-4
        second=(ts[3] if layout=='mismatch' else q)<=r
        c=ctx((T.wrap(True),second,T.named('transfer',p<=q)),layout!='no_sorts')
        return c,(p<=r,)
    if family=='rewrite':
        m,n=ts;left=m*2+0 if layout!='wrong_site' else m*2+1
        return ctx((T.wrap(True),left<=n)),(m*2<=n,)
    if family=='bound':
        return upper_source(case['bound'],case['size'],('U','element'),'different label'),()
    if family=='joint':
        i,j,k,l=ts;targets=(i<=j,k<=l)
        return ctx((T.wrap(True),named_n(targets[0]&targets[1],3,'fresh'))),targets
    if family=='composition':
        x,y,z=ts;return ctx((T.wrap(True),T.named('fresh conjunction',(x<=y)&(y<=z)))),(x<=z,)
    raise AssertionError(family)

class Procedures(unittest.TestCase):
    def test_mixed_transfer_reordered_and_compound(self):
        p,ix=V.from_program(mixed_source());self.assertEqual(ix,(0,1))
        for layout in ('reverse_with_distractor','compound'):
            c,targets=target_for(dict(family='mixed',layout=layout,symbols=['p','q','r']))
            self.assertEqual(p.choices(c),((2,1),))
            self.assertTrue(R.same(p.programs(c,(2,1))[0].run(),targets[0]))
            self.assertEqual(len(p.programs(c,(2,1))[0].steps),2)
            for g in (Y.Grammar(procedures=(p,)),Y.Grammar(procedures=(p,),information=True,incremental=True,optimize_proofs=True)):
                goal=Y.Goal(c,'fact',targets[0])
                r=Y.synthesize(goal,{},g,max_depth=1)
                self.assertEqual(r.status,'proved_fact');self.assertEqual(r.path,((p.name,0,2,1),))
                self.assertTrue(R.same(r.program.run(),targets[0]))
                self.assertEqual(Y.Grammar.from_data(g.to_data()).to_data(),g.to_data())
                self.assertEqual(Y.synthesize(goal,{},g.without('procedure'),max_depth=1).status,'no_program_within_depth')

    def test_guards_and_query_replay(self):
        p,_=V.from_program(mixed_source())
        for layout,names in (('mismatch','pqrs'),('no_sorts','pqr')):
            c,_=target_for(dict(family='mixed',layout=layout,symbols=list(names)))
            q=R.decode(json.loads(json.dumps(R.encode(p.applicability()))))
            env={'context_data':V.canonical(c.to_data())}
            self.assertEqual(T.evaluate(q,env),frozenset());self.assertEqual(T.fast(q)(env),frozenset())
            with self.assertRaises(ValueError):p.expand(c,(2,1))
        c,_=target_for(dict(family='mixed',layout='compound',symbols=list('pqr')))
        env={'context_data':V.canonical(c.to_data())}
        self.assertEqual(T.evaluate(p.applicability(),env),frozenset({(2,1)}))

    def test_typed_sort_links_are_retained(self):
        a,b,c=map(T.var,'abc');facts=(T.named('p',a<=b),b<=c,*(T.member(x,T.integers(0,None)) for x in (a,b,c)))
        context=ctx(facts,False);cert=L.discover((a<=b,b<=c),a<=c)
        prog=O.Program(context,(O.Step('unname',0,(),(0,)),O.Step('algebra_typed',5,(a<=c,L.canonical(cert.to_data()),2),(5,1,2,3,4))),6)
        p,ix=V.from_program(prog);self.assertEqual(ix,tuple(range(5)))
        self.assertEqual(p.code[-1][2],(2,3,4))
        self.assertTrue(R.same(p.programs(context,ix)[0].run(),a<=c))
        with self.assertRaises(ValueError):p.expand(context,(0,1,2,2,2))

    def test_rewrite_and_equation_and_explicit_transport(self):
        p,_=V.from_program(rewrite_source())
        c,target=target_for(dict(family='rewrite',layout='different_expression',symbols=list('mn')))
        self.assertTrue(R.same(p.programs(c,(1,))[0].run(),target[0]))
        c,_=target_for(dict(family='rewrite',layout='wrong_site',symbols=list('mn')))
        self.assertEqual(p.choices(c),())
        a,b,c=map(T.var,'abc');context=ctx((a==b,b==c))
        ep=E.prove(context.assumptions,a==c,context);eq,_=V.from_program(ep)
        x,y,z=map(T.var,'xyz');fresh=ctx((x==y,y==z))
        self.assertTrue(R.same(eq.programs(fresh,(0,1))[0].run(),x==z))
        context=ctx((a+1<=c,a==b))
        _,st=E.make_rewrite(context.numeric_symbols,context.assumptions,0,(0,0),a==b,(1,),explicit=True)
        exp,_=V.from_program(O.Program(context,(st,),2));fresh=ctx((x+1<=z,x==y))
        self.assertTrue(R.same(exp.programs(fresh,(0,1))[0].run(),y+1<=z))

    def test_quantified_and_bound_transfer(self):
        p,_=V.from_program(bound_program());c=upper_source(11,2,('U','x'),'new name')
        goal=Y.Goal(c)
        r=Y.synthesize(goal,{},Y.Grammar(procedures=(p,)),max_depth=1)
        self.assertEqual(r.status,'proved_bound');self.assertEqual(r.certificate.limit,11)
        self.assertEqual(len(r.program.steps),3);self.assertTrue(r.certificate.verify(c,{}))
        self.assertEqual(Y.synthesize(goal,{},max_depth=1).status,'no_program_within_depth')
        # Domain mismatch is rejected even when both tags are correct.
        bad=ctx((c.body,T.member(T.var(c.element),T.var('wrong'))))
        self.assertEqual(p.choices(bad),())

    def test_joint_bundle_generalization(self):
        bundle=joint_source();p,ix=V.from_bundle(bundle)
        self.assertEqual(ix,(2,));self.assertEqual(len(p.code),5);self.assertEqual(len(p.results),2)
        c,targets=target_for(dict(family='joint',symbols=list('ijkl')))
        ss,rs,ff=p.expand(c,(1,));self.assertEqual(len(ss),5)
        self.assertTrue(R.same(tuple(ff[i] for i in rs),targets))
        for i,target in enumerate(targets):
            r=Y.synthesize(Y.Goal(c,'fact',target),{},Y.Grammar(procedures=(p,)),max_depth=1)
            self.assertEqual(r.path,((p.name,i,1),));self.assertEqual(len(r.program.steps),4)
            self.assertTrue(R.same(r.program.run(),target))
        g=Y.Grammar(procedures=(p,),information=True,incremental=True,optimize_proofs=True)
        s=Y.initial(c,g);ch=Y.apply_action(s,(p.name,0,1),g)
        self.assertNotIn(O.key(targets[1]),ch.keys)
        C.verify_snapshot(ch.scope.snapshot())
        self.assertEqual(len(ch.scope.graph.steps),4)

    def test_composition_and_structural_optimization(self):
        p,pieces,tr=composition();self.assertEqual(len(p.code),5)
        opt,report=V.optimize(p);self.assertEqual(len(opt.code),4)
        q=R.decode(report['minimum_query']);w=R.decode(report['witness_query'])
        self.assertEqual(T.evaluate(q,{}),4);self.assertEqual(T.fast(q)({}),4)
        self.assertEqual(witness_term(w,{})['witness'],R.decode(report['witness']))
        c,target=target_for(dict(family='composition',symbols=list('xyz')))
        for proc in (p,opt):
            ss,rs,ff=proc.expand(c,(1,))
            self.assertTrue(R.same(ff[rs[0]],target[0]))
            self.assertTrue(R.same(O.Program(c,ss,rs[0]).run(),target[0]))
        learned,_=V.from_program(opt.programs(c,(1,))[0]);self.assertEqual(len(learned.code),4)
        self.assertEqual(len(V.prune(V.Procedure(1,p.code,(1,))).code),1)

    def test_synthesize_composition_as_new_procedure(self):
        raw,pieces,tr=composition()
        a,b,c=map(T.var,'def');source=ctx((T.named('composition training',(a<=b)&(b<=c)),))
        library=V.Library((*pieces,tr))
        report=V.synthesize_definition(Y.Goal(source,'fact',a<=c),library,max_depth=3)
        self.assertEqual(report['synthesis']['status'],'proved_fact')
        self.assertEqual(len(R.decode(report['synthesis']['path'])),3)
        result=V.Procedure.from_data(report['definition'])
        self.assertEqual(len(result.code),4)
        self.assertEqual(len(V.Procedure.from_data(report['optimization']['source']).code),5)
        fresh,target=target_for(dict(family='composition',symbols=list('xyz')))
        r=Y.synthesize(Y.Goal(fresh,'fact',target[0]),{},Y.Grammar(procedures=(result,)),max_depth=1)
        self.assertEqual(r.path,((result.name,0,1),));self.assertTrue(R.same(r.program.run(),target[0]))
        self.assertIsNone(V.synthesize_definition(Y.Goal(source,'fact',a<=c),library,max_depth=2)['definition'])

    def test_catalog_learning_and_promotion(self):
        learner=V.Learner();a,_=learner.observe(mixed_source())
        self.assertEqual(learner.promote().procedures,())
        learner.observe(mixed_source());self.assertEqual(learner.promote().procedures,())
        b,_=learner.observe(mixed_source('def','new training'));self.assertEqual(a.name,b.name)
        lib=learner.promote();self.assertEqual(len(lib.procedures),1)
        self.assertEqual(V.Library.from_data(json.loads(json.dumps(lib.to_data()))).to_data(),lib.to_data())

    def test_tampering_and_budget(self):
        p,_=V.from_program(mixed_source())
        for field in ('name','input_tags','applicability'):
            d=copy.deepcopy(p.to_data());d[field]=None
            with self.assertRaises(ValueError):V.Procedure.from_data(d)
        with self.assertRaises(ValueError):V.Procedure(2,(('unname',(2,),(),0),),(2,))
        op,rs,gs,payload=p.code[-1];d=json.loads(payload);d['result']=R.encode(T.Node('le',T.Node('hole',0),T.wrap(-999)))
        with self.assertRaises(ValueError):V.Procedure(2,(p.code[0],(op,rs,gs,V.canonical(d))),(3,))
        c=ctx((T.named('a',T.wrap(True)),)*129+(T.wrap(0)<=T.wrap(1),)*129)
        with self.assertRaises(S.SearchIncomplete):p.choices(c)

    def test_unsupported_unbound_numeric_hole(self):
        a=T.var('a');context=ctx((T.wrap(True),))
        context=O.FactContext(context.assumptions,(('var','a'),))
        _,st=E.make_equation(context.numeric_symbols,context.assumptions,a+0==a,(),E.Certificate(()))
        with self.assertRaisesRegex(ValueError,'unbound'):V.from_program(O.Program(context,(st,),1))

if __name__=='__main__':unittest.main()
