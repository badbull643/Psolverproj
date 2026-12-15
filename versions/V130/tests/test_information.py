"""Class-aware symbolic premises, exact proof transport and ordinary queries."""
import copy,itertools,json,unittest
from fractions import Fraction
from unittest.mock import patch
from psolve import information as I,egraph as G,equivalence as E,lemmas as L,terms as T,reasoning as R,obligations as O,synthesis as Y,spaces as S
from psolve.evaluate import witness_term
from test_lemmas import train
from test_equivalence import train as eqtrain

def ctx(ps,*extra):return O.FactContext(ps,L.symbols((*ps,*extra)))
def learn_structured():
    a,b,c,x,y,z=map(T.var,'abcxyz');l=L.Learner()
    for ps,q in [((a+b<=c,0<=b),a<=c),((x*x+(y+1)<=z-1,0<=y+1),x*x<=z-1)]:
        assert l.observe(L.prove(ps,q))
    ls,report=l.learn();assert len(ls)==1
    return ls,report,l

def feedback():
    ls=train()[0];rs=eqtrain()[0];l=L.Learner();results=[]
    a,b,c,x,y,z=map(T.var,'abcxyz')
    for a,b,c in ((a,b,c),(x+1,y*y,z-1)):
        ps=(a<=b+0,b<=c)
        r=Y.synthesize(Y.Goal(ctx(ps),'fact',a<=c),{},Y.Grammar(lemmas=ls,rewrites=rs,information=True),max_depth=1)
        assert r.program and l.observe(r.program);results.append(r)
    learned,report=l.learn();assert len(learned)==1
    return learned,report,results

class Information(unittest.TestCase):
    def test_transitivity_across_equivalent_premises_and_ablation(self):
        a,b,c,d=map(T.var,'abcd');_,trans=train()[0]
        ps=(a<=b,c<=d,b==c);target=a<=d
        for order in itertools.permutations(ps):
            goal=Y.Goal(ctx(order),'fact',target)
            self.assertEqual(Y.synthesize(goal,{},Y.Grammar(lemmas=(trans,),shared=True),max_depth=1).status,'no_program_within_depth')
            r=Y.synthesize(goal,{},Y.Grammar(lemmas=(trans,),information=True),max_depth=1)
            self.assertEqual(r.status,'proved_fact');self.assertTrue(R.same(r.program.run(),target))
            self.assertEqual(len(r.path),1);self.assertTrue(any(s.operation=='rewrite' for s in r.program.steps))
        missing=Y.Goal(ctx(ps[:2]),'fact',target)
        self.assertEqual(Y.synthesize(missing,{},Y.Grammar(lemmas=(trans,),information=True),max_depth=2).status,'no_program_within_depth')

    def test_noncanonical_enode_is_a_lemma_operand(self):
        a,b,c,p=map(T.var,'abcp');ls,_,_=learn_structured()
        ps=(p<=c,0<=b,p==a+b);goal=Y.Goal(ctx(ps),'fact',a<=c)
        for gr in [Y.Grammar(lemmas=ls),Y.Grammar(lemmas=ls,shared=True)]:
            self.assertEqual(Y.synthesize(goal,{},gr,max_depth=2).status,'no_program_within_depth')
        r=Y.synthesize(goal,{},Y.Grammar(lemmas=ls,information=True),max_depth=1)
        self.assertEqual(r.status,'proved_fact')
        self.assertTrue(R.same(r.program.run(),a<=c))
        self.assertTrue(any(s.operation=='rewrite' and R.same(s.arguments[1],p==a+b) for s in r.program.steps))
        i=I.InformationIndex(goal.context,ls,requests=(goal.target,))
        self.assertTrue(R.same(i.graph.nodes[i.graph.representative(i.graph.ids[O.key(a+b)])].term,p))

    def test_requests_seed_expressions_but_not_truth(self):
        a,b,c,d=map(T.var,'abcd');ls=train()[0];rs=eqtrain()[0]
        gr=Y.Grammar(lemmas=ls,rewrites=rs,information=True)
        goal=Y.Goal(ctx((a<=b,c<=d,b==c)),'fact',a<=d+0)
        r=Y.synthesize(goal,{},gr,max_depth=1)
        self.assertEqual(r.status,'proved_fact');self.assertTrue(R.same(r.program.run(),goal.target))
        for target in (b<=a,a<b,a!=b):
            self.assertEqual(Y.synthesize(Y.Goal(ctx((a<=b,)),'fact',target),{},gr,max_depth=1).status,'no_program_within_depth')
        for target,ps,st in [(a+0==a,(),'proved_fact'),(a==b,(),'no_program_within_depth')]:
            r=Y.synthesize(Y.Goal(ctx(ps,a,b),'fact',target),{},gr,max_depth=1)
            self.assertEqual(r.status,st)

    def test_bucket_sharing_and_exact_cheapest_witness(self):
        a,b,c,d=map(T.var,'abcd');_,trans=train()[0]
        ps=(a<=b,a<=c,c<=d,b==c)
        i=I.InformationIndex(ctx(ps),(trans,),requests=(a<=d,))
        self.assertEqual(sorted(map(len,i.buckets.values())),[1,1,2])
        self.assertEqual(i.witness(a<=b),(0,0));self.assertEqual(i.witness(a<=c),(1,1))
        actions=i.actions();stats=i.stats();self.assertEqual(stats['raw_operand_tuples'],9)
        self.assertEqual(stats['class_operand_tuples'],4);self.assertEqual(stats['matched_proposals'],1)
        row=next(a0 for a0 in actions if R.same(a0.program.run(),a<=d))
        self.assertEqual(len(row.program.steps),1)
        snap=i.snapshot();self.assertEqual(I.verify_snapshot(snap)['fact_classes'],3)
        bad=copy.deepcopy(snap);bad['classes'][0]['facts'].append(999)
        with self.assertRaises(ValueError):I.verify_snapshot(bad)

    def test_scope_type_evidence_is_required_and_replayed(self):
        a,b,c,d=map(T.var,'abcd');_,trans=train()[0];D=T.integers(-10,10)
        ps=(a<=b,c<=d,b==c,T.named('a-is-integer',T.member(a,D)),*(T.member(t,D) for t in (b,c,d)))
        gr=Y.Grammar(lemmas=(trans,),information=True);goal=Y.Goal(O.FactContext(ps),'fact',a<=d)
        self.assertEqual(Y.synthesize(goal,{},gr,max_depth=1).status,'no_program_within_depth')
        r=Y.synthesize(goal,{},gr,max_depth=2);self.assertEqual(r.status,'proved_fact')
        step=r.program.steps[-1];self.assertEqual(step.operation,'algebra_typed');self.assertGreater(len(step.premises),2)
        bad=O.Step(step.operation,step.source,step.arguments,step.premises[:-1])
        with self.assertRaises(ValueError):O.Program(r.program.obligation,r.program.steps[:-1]+(bad,),r.program.result).run()
        self.assertTrue(any('member' in q['display'] for q in Y.requirements(r,{},gr)))
        self.assertEqual(Y.synthesize(Y.Goal(O.FactContext(ps[:3]),'fact',a<=d),{},gr,max_depth=2).status,'no_program_within_depth')

    def test_guard_route_query_and_recursive_subgoal(self):
        a,b,k,h=map(T.var,'abkh');scale=train()[0][0];rs=eqtrain()[0]
        target=k*a<=k*b;ps=(a<=b,T.named('guard',0<=k+0))
        c=ctx(ps,k);gr=Y.Grammar(lemmas=(scale,),rewrites=rs,information=True)
        report=Y.diagnose(Y.Goal(c,'fact',target),{},2,max_depth=1,grammar=gr)
        self.assertEqual(report['status'],'unresolved')
        route=report['information_requirements'][0]
        self.assertEqual([p['status'] for p in route['premises']],['established','missing'])
        missing=R.decode(route['premises'][1]['premise'])
        sub=Y.synthesize(Y.Goal(c,'fact',missing),{},gr,max_depth=2)
        self.assertEqual(sub.status,'proved_fact');self.assertTrue(R.same(sub.program.run(),0<=k))
        r=Y.synthesize(Y.Goal(c,'fact',target),{},gr,max_depth=2)
        self.assertEqual(r.status,'proved_fact')
        for facts,expected in [((a<=b,0<=h,k==h),0),((a<=b,k<=0),1)]:
            context=ctx(facts,k);q=I.minimum_missing_query(context,target,(scale,),rs)
            self.assertEqual(T.evaluate(q,{}),expected);self.assertEqual(T.fast(q)({}),expected)
        q=I.requirement_query(c,target,(scale,),rs)
        self.assertEqual(T.evaluate(q,{}),T.fast(q)({}))

    def test_strict_relations_not_collapsed(self):
        a,b,c,d=map(T.var,'abcd');ls=train()[0]
        context=ctx((a<=b,a<b,c<=d,b==c,a!=b))
        i=I.InformationIndex(context,ls);self.assertEqual(len(i.buckets),5)
        self.assertEqual({k[0] for k in i.buckets},{'le','lt','eq','ne'})

    def test_portable_cost_and_proof_query(self):
        a,b,c,d=map(T.var,'abcd');ls=train()[0];context=ctx((a<=b,c<=d,b==c));target=a<=d
        gr=Y.Grammar(lemmas=ls,information=True);r=Y.synthesize(Y.Goal(context,'fact',target),{},gr,max_depth=1)
        for q in (I.action_query(context,ls,requests=(target,)),I.minimum_query(context,target,ls),r.query):
            q=R.decode(json.loads(json.dumps(R.encode(q))));self.assertEqual(T.evaluate(q,{}),T.fast(q)({}))
        self.assertEqual(T.fast(I.minimum_query(context,target,ls))({}),len(r.program.steps))
        self.assertEqual(witness_term(r.query,{})['witness'][0],r.path)
        p=O.Program.from_data(json.loads(json.dumps(r.program.to_data())))
        i=I.InformationIndex(context,ls);i.actions();snap=i.snapshot()
        with patch.object(G.Graph,'match',side_effect=AssertionError),patch.object(I.InformationIndex,'actions',side_effect=AssertionError):
            self.assertTrue(R.same(p.run(),target));I.verify_snapshot(snap)
        bad=O.Program(p.obligation,p.steps[:-1]+(O.Step(p.steps[-1].operation,p.steps[-1].source,p.steps[-1].arguments,(0,0)),),p.result)
        with self.assertRaises(ValueError):bad.run()

    def test_cost_query_selects_between_distinct_verified_routes(self):
        a,b,c,d,e=map(T.var,'abcde');ls=train()[0];target=a<=d
        context=ctx((a<=b,c<=d,b==c,a<=e,e==d))
        q=I.action_query(context,ls,requests=(target,));rows=[r for r in T.fast(q)({}) if r[3]==O.key(target)]
        self.assertGreaterEqual(len({r[4] for r in rows}),2)
        m=I.minimum_query(context,target,ls)
        self.assertEqual(T.evaluate(m,{}),min(r[4] for r in rows))
        r=Y.synthesize(Y.Goal(context,'fact',target),{},Y.Grammar(lemmas=ls,information=True),max_depth=1)
        self.assertEqual(len(r.program.steps),min(row[4] for row in rows))

    def test_budget_not_negative_proof(self):
        a,b,c,d=map(T.var,'abcd');ls=train()[0];context=ctx((a<=b,c<=d,b==c))
        for limits in (G.Limits(nodes=1),G.Limits(matches=1)):
            with self.assertRaises(S.SearchIncomplete):T.fast(I.action_query(context,ls,limits=limits))({})
        with patch.object(I,'catalog',side_effect=S.SearchIncomplete('test catalogue budget')):
            r=Y.synthesize(Y.Goal(context,'fact',a<=d),{},Y.Grammar(lemmas=ls,information=True),max_depth=1)
            self.assertEqual(r.status,'budget_exhausted')

    def test_feedback_from_engine_generated_class_proofs(self):
        ls,report,results=feedback();self.assertEqual(report['candidates'][0]['status'],'certified')
        a,b,c=map(T.param,'ABC');ps=(a<=b+0,b<=c)
        r=Y.synthesize(Y.Goal(ctx(ps),'fact',a<=c),{},Y.Grammar(lemmas=ls),max_depth=1)
        self.assertEqual(r.status,'proved_fact');self.assertEqual(len(r.program.steps),1)
        self.assertTrue(all(len(r.program.steps)>1 for r in results))

    def test_set_reduction_bound_and_ordinary_solver(self):
        from psolve import termops as TO
        ls=train()[0];rs=eqtrain()[0];s,x=T.var('S'),T.var('x')
        body=T.forall(x,s,x<=x*x+0+0)&T.forall(x,s,x*x<=7)
        for k in (2,3):
            d=T.subsets(T.integers(1,None),k);o=O.UpperBoundObligation.create('S',d,body)
            g=Y.Grammar(lemmas=ls,rewrites=rs,information=True)
            r=Y.synthesize(Y.Goal(o),{},g,max_depth=5);self.assertEqual(r.status,'proved_bound')
            self.assertEqual(len(r.path),5);self.assertEqual(r.certificate.limit,7);self.assertTrue(r.certificate.verify(o,{}))
            red=TO.SetReduction('S',d,body);red.procedure_session=Y.ProcedureSession(o,g)
            self.assertEqual(red.decide({}),k==2)
            cert,meta=red.procedure_session.solve({});self.assertTrue(cert.verify(o,{}));self.assertGreater(meta['information_actions'],0)
if __name__=='__main__':unittest.main()
