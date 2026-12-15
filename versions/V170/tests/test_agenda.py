"""V130 partial-hole agenda, checked distillation, and compatibility."""
import json,copy,unittest
from unittest.mock import patch
from psolve import agenda as A,distill as F,planning as B,definitions as D,procedures as V,terms as T,reasoning as R,obligations as O,proofopt as P,synthesis as Y,scoped as SC
from psolve.evaluate import witness_term
from test_planning import libraries,ctx,definition,case as previous
from test_contracts import select
FAST=A.Limits(solutions=1,states=128,trials=512,leaf_trials=96)
def transitivity():return D.GuardedDefinition.create(select('family_alignment')[1]['selected']['certificate'])
def grammar(ds=(),ps=(),rules=('conjunct','unname','instantiate_one')):
    return Y.Grammar(definitions=ds,procedures=ps,rules=rules,planning=True,agenda=True,plan_direct=False)
def hidden(names='pqr',labels=('left','right'),reverse=False):
    a,b,c=map(T.var,names);ps=(T.named(labels[0],a<=b),T.named(labels[1],b<=c));t=a<=c
    return ctx(ps[::-1] if reverse else ps,(t,)),(t,),grammar((transitivity(),))
def case(n):
    s,_,_,u=libraries();tr=transitivity();p,q,r,h=map(T.var,'pqrh')
    if n=='hidden_middle':return hidden()
    if n=='recursive_hidden_middle':
        t=h*p<=h*r;return ctx((T.named('left',p<=q),T.named('right',h*q<=h*r),T.named('guard',0<=h)),(t,)),(t,),grammar((s,tr))
    if n in ('wrong_middle','missing_sort','budget'):
        t=p<=r;ps=(T.named('left',p<=q),T.named('right',(h if n=='wrong_middle' else q)<=r))
        return (O.FactContext(ps) if n=='missing_sort' else ctx(ps,(t,))),(t,),grammar((tr,))
    if n=='cycle':
        a,b=map(D.hole,range(2));c=D.Contract((a<=b,),(a<=b,))
        cy=D.GuardedDefinition.create(D.certify(c,V.Procedure(1,(),(0,))))
        return ctx((T.wrap(True),),(p<=q,)),(p<=q,),grammar((cy,),rules=())
    if n in ('joint_shared','quantified_leaf'):
        c,ts,g=previous('shared_joint' if n=='joint_shared' else 'quantified_transfer')
        return c,ts,grammar(g.definitions,g.procedures)
    raise ValueError(n)
def report(name,limits=FAST):
    c,ts,g=case(name);d=A.descriptor(c,ts,g,A.Limits(trials=1) if name=='budget' else limits);return d,A.select(d)
def fit_pair(cases):
    items=[]
    for c,ts,g in cases:
        d=A.descriptor(c,ts,g,FAST);r=A.select(d);assert r['bundle'];items.append((d,r))
    data=F.descriptor(tuple(items));report=F.select(data);assert report['selected']
    return data,report,F.verify_record(data,report['selected'])
def generation1():
    return fit_pair((hidden('pqr',('left','right')),hidden('xyz',('red','blue'),True)))
def second_context(names,labels,g):
    a,b,c,d=map(T.var,names);t=a<=d
    ps=tuple(T.named(label,term) for label,term in zip(labels,(a<=b,b<=c,c<=d)))
    return ctx(ps,(t,)),(t,),g
def generation2(first):
    a,b,c=map(D.hole,range(3))
    bridge=definition(D.Contract((D.named(0,a<=b),b<=c),(a<=c,)))
    g=grammar((first,bridge),rules=())
    return fit_pair((second_context('abcd',('A','B','C'),g),second_context('wxyz',('D','E','F'),g)))
class AgendaTests(unittest.TestCase):
    def test_hidden_middle(self):
        c,ts,g=case('hidden_middle');d,r=report('hidden_middle')
        self.assertEqual(r['score'],3);self.assertGreater(r['stats']['partial_matches'],0);self.assertTrue(A.verify_report(d,r))
        self.assertEqual(B.select(B.descriptor(c,ts,g.without('agenda')))['status'],'no_plan_in_grammar')
        s=Y.synthesize(Y.Goal(c,'fact',ts[0]),{},g,max_depth=1);self.assertEqual(s.path,(('plan',0),));self.assertTrue(R.same(s.program.run(),ts[0]))
    def test_recursive_binding(self):
        d,r=report('recursive_hidden_middle');self.assertEqual(r['score'],5);self.assertEqual(len(r['calls']),2);A.verify_report(d,r)
        self.assertLess(r['stats']['expanded'],50)
    def test_joint(self):
        c,ts,g=case('joint_shared');d,r=report('joint_shared')
        self.assertEqual(r['score'],3)
        self.assertEqual(sum(A.select(A.descriptor(c,(t,),g,FAST))['score'] for t in ts),4);A.verify_report(d,r)
    def test_negative_and_budget(self):
        for n in ('wrong_middle','missing_sort','cycle'):
            d,r=report(n);self.assertIsNone(r['bundle']);A.verify_report(d,r)
        self.assertGreater(report('cycle')[1]['stats']['cycle_rejections'],0)
        self.assertEqual(report('budget')[1]['status'],'unresolved_budget')
    def test_unification(self):
        x=T.Node(A.META,'hole',0,0);y=T.Node(A.META,'hole',1,0);l=T.Node(A.META,'label_hole',0,0);p=T.var('p')
        self.assertIsNone(A.unify(x,x+1,{}));self.assertIsNone(A.unify(x,l,{}));self.assertIsNone(A.unify(x,T.named('x',p<=1),{}))
        s=A.unify(x,y+1,{});s=A.unify(y,p,s);self.assertTrue(R.same(A.resolve(x,s),p+1))
        self.assertIsNone(A.unify(x,T.wrap('label'),{}))
    def test_quantified_leaf(self):
        c,ts,g=case('quantified_leaf');d,r=report('quantified_leaf');self.assertEqual(r['score'],3);A.verify_report(d,r)
        s=Y.synthesize(Y.Goal(c),{},g,max_depth=1);self.assertEqual(s.path,(('plan',0),));self.assertTrue(s.certificate.verify(c,{}))
    def test_distillation_two_generations(self):
        d,r,first=generation1();self.assertEqual(r['score'],3)
        e,ts,_=hidden('uvw',('fresh a','fresh b'),True)
        g=Y.Grammar(definitions=(first,),rules=())
        result=Y.synthesize(Y.Goal(e,'fact',ts[0]),{},g,max_depth=1)
        self.assertTrue(result.path[0][0].startswith('definition_'));self.assertTrue(R.same(result.program.run(),ts[0]))
        d2,r2,second=generation2(first);self.assertEqual(r2['score'],5)
        e,ts,_=second_context('lmno',('fresh1','fresh2','fresh3'),g)
        result=Y.synthesize(Y.Goal(e,'fact',ts[0]),{},Y.Grammar(definitions=(second,),rules=()),max_depth=1)
        self.assertTrue(result.path[0][0].startswith('definition_'));self.assertTrue(R.same(result.program.run(),ts[0]))
        for d0,r0 in ((d,r),(d2,r2)):
            q=R.decode(r0['query']);self.assertEqual(T.fast(q)({}),T.evaluate(q,{}));F.verify_record(d0,r0['selected'])
            bad=copy.deepcopy(r0['selected']);bad['anchor']=99
            with self.assertRaises(ValueError):F.verify_record(d0,bad)
    def test_replay_independent_and_scope(self):
        d,r=report('recursive_hidden_middle')
        q=R.decode(r['query']);self.assertEqual(T.evaluate(q,{}),T.fast(q)({}));self.assertTrue(R.same(witness_term(R.decode(r['witness_query']),{})['witness'],R.decode(r['witness'])))
        with patch.object(A.Agenda,'__init__',side_effect=AssertionError),patch.object(D,'certify',side_effect=AssertionError),patch.object(V.Procedure,'expand',side_effect=AssertionError):
            P.verify_bundle(r['bundle'])
        c,ts,g=case('hidden_middle');g=Y.Grammar(definitions=g.definitions,agenda=True,planning=True,plan_direct=False,information=True,incremental=True,optimize_proofs=True)
        result=Y.synthesize(Y.Goal(c,'fact',ts[0]),{},g,max_depth=1);self.assertEqual(result.path,(('plan',0),));SC.verify_snapshot(Y.replay_path(c,result.path,Y.goal_grammar(Y.Goal(c,'fact',ts[0]),g)).scope.snapshot())
        self.assertEqual(Y.Grammar.from_data(g.to_data()).to_data(),g.to_data())
    def test_available_and_tamper(self):
        c,ts,g=case('hidden_middle');r=A.select(A.descriptor(c,ts,g,FAST,available=(0,)))
        self.assertIsNone(r['bundle'])
        d,r=report('hidden_middle');bad=copy.deepcopy(r);bad['calls'][0]['result']=0
        with self.assertRaises(ValueError):A.verify_report(d,bad)
if __name__=='__main__':unittest.main()
