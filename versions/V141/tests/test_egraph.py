"""V122 proof-carrying class search, extraction, and integration controls."""
import copy,json,os,tempfile,unittest,itertools
from fractions import Fraction
from unittest.mock import patch
from pathlib import Path
from psolve import egraph as G,equivalence as E,lemmas as L,terms as T,reasoning as R,obligations as O,synthesis as Y,spaces as S
from psolve.evaluate import witness_term
from test_equivalence import train,ctx,factctx

def learn_cost_rules():
    a,x,y=map(T.var,'axy')
    l=E.Learner()
    for q in (3*a==(a+a)+a,3*(x*y)==((x*y)+(x*y))+(x*y),a-a==0,x*y-x*y==0):
        assert l.observe(E.prove((),q))
    rules,report=l.learn();assert len(rules)==2
    return rules,report,l

def repeat(t,depth):
    for _ in range(depth):t=t+t
    return t

def check_result(r):
    assert r['status']=='proved_representation'
    p=O.Program.from_data(r['program'])
    assert R.same(p.run(),R.decode(r['original'])==R.decode(r['form']))
    G.verify_snapshot(r['graph'])
    return p

class EGraph(unittest.TestCase):
    def test_congruence_closure_uses_transitive_assumption_chain(self):
        a,b,c=map(T.var,'abc');context=factctx((a==b,b==c))
        g=G.Graph(context,(a*c,b*b)).saturate()
        i,j=g.seed_ids;self.assertEqual(g.find(i),g.find(j));self.assertGreaterEqual(g.stats()['congruence_unions'],1)
        p=g.program(g.explain(i,j))
        self.assertTrue(R.same(p.run(),a*c==b*b))
        self.assertTrue(any(s.operation=='rewrite' for s in p.steps))
        self.assertEqual(G.verify_snapshot(g.snapshot())['unions'],len(g.edges))
        other=G.Graph(O.FactContext((a==b,),L.symbols((a,b,c))),(a*c,b*b))
        self.assertNotEqual(other.find(other.seed_ids[0]),other.find(other.seed_ids[1]))
        with self.assertRaises(ValueError):other.explain(*other.seed_ids)

    def test_repeated_holes_match_eclasses_and_need_actual_assumption(self):
        rules,_,_=learn_cost_rules();a,b=map(T.var,'ab')
        c=factctx((a==b,))
        old=E.optimize(a-b,c,Y.Grammar(rewrites=rules),max_depth=2)
        self.assertNotEqual(old['cost'],1)
        r=G.optimize(a-b,c,rules,mode='simplify');p=check_result(r)
        self.assertEqual(r['costs']['size'],1)
        self.assertTrue(R.same(p.run(),a-b==0))
        self.assertGreater(r['stats']['congruence_unions'],0)
        r2=G.optimize(a-b,ctx(a,b),rules,mode='simplify');check_result(r2)
        self.assertEqual(r2['costs']['size'],3)
        # Remove the actual equality premise, preserving numeric types: proof fails.
        wrong=O.Program(ctx(a,b),p.steps,p.result)
        with self.assertRaises((ValueError,IndexError)):wrong.run()

    def test_class_match_through_nonrepresentative_enodes(self):
        rules,_,_=train();a,b,c,p,q=map(T.var,'abcpq')
        context=factctx((p==a*b,q==a*c))
        result=G.optimize(p+q,context,rules,mode='simplify',available=L.symbols((a,b,c)))
        check_result(result)
        self.assertTrue(R.same(R.decode(result['form']),a*(b+c)))
        self.assertGreater(result['stats']['congruence_unions'],0)

    def test_shared_repetition_not_cartesian_expansion(self):
        rules,_,_=train();a=T.var('a');t=repeat(a+0,3)
        r=G.optimize(t,ctx(a),rules,mode='simplify');p=check_result(r)
        self.assertEqual(E.cost(t),31);self.assertEqual(r['costs']['size'],15)
        self.assertLessEqual(r['stats']['canonical_enodes'],6);self.assertEqual(r['stats']['unions'],1)
        self.assertTrue(R.same(p.run(),t==repeat(a,3)))
        v121=E.optimize(t,ctx(a),Y.Grammar(rewrites=rules),max_depth=3,max_states=64)
        self.assertEqual(v121['status'],'budget_exhausted')

    def test_distinct_cost_objectives_and_portable_frontier(self):
        rules,_,_=learn_cost_rules();a=T.var('a');c=ctx(a)
        size=G.optimize(3*a,c,rules,objective='size')
        work=G.optimize(3*a,c,rules,objective='work')
        for r in (size,work):
            check_result(r);self.assertEqual(r['extraction_status'],'fixed_point')
            q=R.decode(json.loads(json.dumps(r['minimum_query'])))
            self.assertEqual(T.evaluate(q,{}),r['score']);self.assertEqual(T.fast(q)({}),r['score'])
            self.assertTrue(witness_term(R.decode(r['witness_query']),{})['value'])
        self.assertEqual(size['costs'],{'size':3,'work':4,'information':1})
        self.assertEqual(work['costs'],{'size':5,'work':2,'information':1})
        self.assertTrue(R.same(R.decode(work['form']),(a+a)+a))
        self.assertEqual(size['frontier'],work['frontier'])

    def test_information_objective_and_available_symbols(self):
        rules,_,_=learn_cost_rules();a,b=map(T.var,'ab')
        result=G.optimize(a-b,factctx((a==b,)),rules,objective='information',available=())
        check_result(result);self.assertEqual(result['costs']['information'],0)
        result=G.optimize(b,factctx((a==b,)),(),available=L.symbols((a,)))
        check_result(result);self.assertTrue(R.same(R.decode(result['form']),a))
        missing=G.optimize(b,ctx(a,b),(),available=L.symbols((a,)))
        self.assertEqual(missing['status'],'no_representation_in_frontier')

    def test_conditional_schemes_use_proved_eclass_equalities(self):
        a,b,c,x,y,z=map(T.var,'abcxyz');l=E.Learner()
        for ps,q in [((a==b,),a*c==b*c),((x+1==y*y,),(x+1)*(z-2)==y*y*(z-2))]:
            l.observe(E.prove(ps,q))
        schemes,_=l.learn()
        context=factctx((a==b,b==c))
        g=G.Graph(context,(a*c,b*c),schemes).saturate()
        self.assertEqual(g.find(g.seed_ids[0]),g.find(g.seed_ids[1]))
        p=g.program(g.explain(*g.seed_ids));self.assertTrue(R.same(p.run(),a*c==b*c))
        # More informative conditional rule: if s=s*t then t*s=s.
        # Use exact equality of a constructed premise, not an asserted guard.
        h=T.Node('hole',0);k=T.Node('hole',1)
        premise=h==h*k;eq=k*h==h
        cert=E.discover((premise,),eq,True);rule=E.Scheme((premise,),eq,cert)
        r=G.optimize(b*a,factctx((a==a*b,)),(rule,),mode='explore')
        check_result(r);self.assertEqual(r['costs']['size'],1)
        absent=G.optimize(b*a,ctx(a,b),(rule,),mode='explore')
        check_result(absent);self.assertEqual(absent['costs']['size'],3)

    def test_cycles_and_limits_are_not_global_optima(self):
        rules,_,_=train();a=T.var('a')
        r=G.optimize(a+0,ctx(a),rules,mode='explore');check_result(r)
        self.assertEqual(r['costs']['size'],1)
        self.assertEqual(r['extraction_status'],'fixed_point')
        r=G.optimize(a+0,ctx(a),rules,limits=G.Limits(nodes=2))
        self.assertEqual(r['status'],'budget_exhausted')
        r=G.optimize(a+0,ctx(a),rules,limits=G.Limits(matches=1))
        check_result(r);self.assertEqual(r['graph_status'],'budget_exhausted')
        self.assertEqual(r['costs']['size'],3)

    def test_snapshot_and_proof_tampering_rejected(self):
        rules,_,_=learn_cost_rules();a,b=map(T.var,'ab')
        r=G.optimize(a-b,factctx((a==b,)),rules,mode='simplify');p=check_result(r)
        snapshot=r['graph']
        for bad in ('union','partition','child'):
            d=copy.deepcopy(snapshot)
            if bad=='union':d['unions'][0]['proof']=999
            elif bad=='partition':d['classes'][0]['members'].append(999)
            else:
                i=next(i for i,n in enumerate(d['nodes']) if n['children']);d['nodes'][i]['children'][0]=i
            with self.assertRaises((ValueError,IndexError)):G.verify_snapshot(d)
        with patch.object(G.Graph,'saturate',side_effect=AssertionError),patch.object(E,'discover',side_effect=AssertionError):
            self.assertTrue(R.same(p.run(),a-b==0));G.verify_snapshot(snapshot)

    def test_numeric_membership_required(self):
        a,b=map(T.var,'ab');d=T.integers(-10,10)
        result=G.optimize(a-b,O.FactContext((a==b,T.member(a,d),T.member(b,d))),learn_cost_rules()[0],mode='simplify')
        check_result(result);self.assertEqual(result['costs']['size'],1)
        self.assertEqual(G.optimize(a-b,O.FactContext((a==b,T.member(a,d))),learn_cost_rules()[0])['status'],'unsupported')

    def test_learning_from_shared_class_certificate(self):
        rules,_,_=learn_cost_rules();learner=E.Learner()
        a,b,x,y=map(T.var,'abxy')
        for p,q in ((a,b),(x+1,y*y)):
            r=G.optimize(p-q,factctx((p==q,)),rules,mode='simplify')
            self.assertTrue(learner.observe(check_result(r)))
        schemes,report=learner.learn();self.assertEqual(len(schemes),1)
        self.assertEqual(report['candidates'][0]['status'],'certified')
        s=schemes[0];self.assertEqual(len(s.premises),1);self.assertTrue(s.certificate.verify(s.premises,s.equation,True))
        p,q=map(T.param,'pq')
        r=Y.synthesize(Y.Goal(factctx((p==q,p-q<=3)),'fact',T.wrap(0)<=3),{},Y.Grammar(rewrites=schemes),max_depth=1)
        self.assertEqual(r.status,'proved_fact')

    def test_shared_action_expands_to_old_kernel_and_reuses_bound_solver(self):
        rules,_,_=train();a,b,c=map(T.var,'abc');ps=(a*b+a*0<=c,)
        q=Y.Goal(factctx(ps),'fact',a*b<=c)
        direct=Y.synthesize(q,{},Y.Grammar(rewrites=rules),max_depth=1)
        self.assertEqual(direct.status,'no_program_within_depth')
        g=Y.Grammar(rewrites=rules,shared=True)
        r=Y.synthesize(q,{},g,max_depth=1);self.assertEqual(r.status,'proved_fact');self.assertEqual(r.path,(('shared',0),))
        self.assertTrue(all(s.operation in ('equation','rewrite') for s in r.program.steps))
        self.assertTrue(R.same(r.program.run(),q.target))
        self.assertTrue(T.fast(R.decode(R.encode(r.query)))({}))
        from test_lemmas import train as inequalities
        from psolve import termops as TO
        ls,_,_=inequalities();s,x=T.var('S'),T.var('x')
        # Two equivalent-but-structurally mismatched representations.
        body=T.forall(x,s,x<=x*x+0+0)&T.forall(x,s,x*x<=7)
        for k in (2,3):
            d=T.subsets(T.integers(1,None),k);o=O.UpperBoundObligation.create('S',d,body)
            r=Y.synthesize(Y.Goal(o),{},Y.Grammar(lemmas=ls,rewrites=rules,shared=True))
            self.assertEqual(r.status,'proved_bound');self.assertEqual(r.certificate.limit,7);self.assertTrue(r.certificate.verify(o,{}))
            self.assertTrue(any(a[0]=='shared' for a in r.path))
            red=TO.SetReduction('S',d,body);red.procedure_session=Y.ProcedureSession(o,grammar=Y.Grammar(lemmas=ls,rewrites=rules,shared=True))
            self.assertEqual(red.decide({}),k==2)
            cert,meta=red.procedure_session.solve({});self.assertTrue(cert.verify(o,{}))
            self.assertGreaterEqual(meta['shared_actions'],1)

if __name__=='__main__':unittest.main()
