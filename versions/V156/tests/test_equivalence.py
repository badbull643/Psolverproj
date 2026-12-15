"""V121 exposed proof, abstraction, type evidence and representation experiments."""
import copy,itertools,json,os,tempfile,unittest
from unittest.mock import patch
from fractions import Fraction
from pathlib import Path
from psolve import equivalence as E,lemmas as L,terms as T,reasoning as R,obligations as O,synthesis as Y,macros as M,spaces as S
from psolve.evaluate import witness_term

def ctx(*terms):return O.FactContext((),L.symbols(terms))
def factctx(ps):return O.FactContext(ps,L.symbols(ps))
def train():
    a,b,c,x,y,z=map(T.var,'abcxyz')
    l=E.Learner()
    for eq in (a*b+a*c==a*(b+c),(x+1)*(y*y)+(x+1)*(z-2)==(x+1)*(y*y+(z-2)),a+0==a,x*y+0==x*y):
        p=E.prove((),eq);assert p and R.same(p.run(),eq) and l.observe(p)
    rules,report=l.learn();assert len(rules)==2
    return rules,report,l

def second_round(rules):
    a,b,x,y=map(T.var,'abxy')
    l=E.Learner();obs=[]
    for p,q in ((a,b),(x+1,y*y)):
        expr=p*q+p*0
        rec=E.optimize(expr,ctx(p,q),Y.Grammar(rewrites=rules),max_depth=3)
        assert rec['status']=='proved_minimum_within_depth' and R.same(R.decode(rec['form']),p*q)
        proof=O.Program.from_data(rec['program']);assert l.observe(proof)
        obs.append(rec)
    learned,report=l.learn();assert len(learned)==1
    return learned,report,obs

def neutral_rules():
    a,b,x,y=map(T.var,'abxy')
    l=E.Learner()
    for eq in (a+b==b+a,(x*y)+(x-1)==(x-1)+(x*y),a+(-a)==0,(x*y)+(-(x*y))==0):
        assert l.observe(E.prove((),eq))
    rules,report=l.learn();return rules,report

class Equivalence(unittest.TestCase):
    def test_exact_equality_and_signed_multipliers(self):
        a,b,c=map(T.var,'abc')
        q=a*c==b*c;ps=(a==b,)
        p=E.prove(ps,q);self.assertTrue(R.same(p.run(),q))
        r=E.prove(ps,b*c==a*c);self.assertTrue(R.same(r.run(),b*c==a*c))
        self.assertIsNone(E.prove(ps,a+c==b*c))
        q=(a+b)*(a-b)==a*a-b*b
        p=E.prove((),q);self.assertIsNone(p.steps[0].source);self.assertFalse(p.steps[0].premises)
        self.assertTrue(R.same(p.run(),q))
        target=Y.Goal(ctx(a,b),'fact',q)
        r=Y.synthesize(target,{},Y.Grammar(equations=(q,)),max_depth=1)
        self.assertEqual(r.status,'proved_fact');self.assertTrue(R.same(r.program.run(),q))
        self.assertTrue(T.evaluate(r.query,{}));self.assertTrue(T.fast(r.query)({}))

    def test_equation_replay_independent_and_tampering(self):
        a,b=map(T.var,'ab')
        p=E.prove((a==b,),a+1==b+1)
        restored=O.Program.from_data(json.loads(json.dumps(p.to_data())))
        with patch.object(E,'discover',side_effect=AssertionError):
            self.assertTrue(R.same(restored.run(),a+1==b+1))
        st=p.steps[0]
        forged=O.Step('equation',st.source,(a+1==b+2,st.arguments[1],1),st.premises)
        with self.assertRaises(ValueError):O.Program(p.obligation,(forged,),p.result).run()
        forged=O.Step('equation',None,st.arguments,())
        with self.assertRaises(ValueError):O.Program(p.obligation,(forged,),p.result).run()

    def test_integer_membership_is_exact_and_supports_numeric_type(self):
        x,y=map(T.var,'xy');d=T.integers(-10,10)
        m=T.member(x,d)
        for v,expected in [(1,True),(Fraction(1),True),(True,False),(1.0,False),(Fraction(1,2),False),(11,False)]:
            self.assertEqual(T.evaluate(m,{'x':v}),expected)
            self.assertEqual(T.fast(m)({'x':v}),expected)
        self.assertTrue(1 in S.integers(None,None))
        q=x+y==y+x; c=O.FactContext((T.member(x,d),T.member(y,d)))
        p=E.prove((),q,c);self.assertEqual(p.steps[0].premises,(0,1))
        self.assertTrue(R.same(p.run(),q))
        with self.assertRaises(ValueError):O.Program(O.FactContext((T.member(x,d),T.member(y,T.reals(-10,10)))),p.steps,p.result).run()
        self.assertIsNone(E.prove((),q,O.FactContext((T.member(x,d),))))
        self.assertIsNone(E.prove((),q,O.FactContext((T.member(x,d),T.member(y,T.wrap(frozenset((1,2))))))))

    def test_derived_membership_types_extend_v120_lemmas(self):
        from test_lemmas import train as inequalities
        _,trans=inequalities()[0]
        a,b,c=map(T.var,'abc');d=T.integers(-10,10)
        ps=(a<=b,b<=c,T.named('type',T.member(a,d)),T.member(b,d),T.member(c,d))
        g=Y.Grammar(lemmas=(trans,))
        goal=Y.Goal(O.FactContext(ps),'fact',a<=c)
        self.assertEqual(Y.synthesize(goal,{},g,max_depth=1).status,'no_program_within_depth')
        r=Y.synthesize(goal,{},g,max_depth=2)
        self.assertEqual(r.status,'proved_fact');self.assertEqual(r.program.steps[-1].operation,'algebra_typed')
        self.assertEqual(len(r.program.steps[-1].premises),5)
        self.assertTrue(R.same(r.program.run(),a<=c))
        self.assertTrue(any('member' in row['display'] for row in Y.requirements(r,{},g)))
        step=r.program.steps[-1]
        bad=O.Step(step.operation,step.source,step.arguments,step.premises[:-1])
        with self.assertRaisesRegex(ValueError,'sort'):O.Program(r.program.obligation,r.program.steps[:-1]+(bad,),r.program.result).run()

    def test_explicit_equality_congruence_not_arbitrary_substitution(self):
        a,b,c=map(T.var,'abc')
        ps=(a==b,a*c<=c)
        goal=Y.Goal(factctx(ps),'fact',b*c<=c)
        g=Y.Grammar(congruence=True,rewrite_mode='explore')
        r=Y.synthesize(goal,{},g,max_depth=1);self.assertEqual(r.status,'proved_fact')
        self.assertEqual(r.program.steps[-1].operation,'rewrite');self.assertIsNone(r.program.steps[-1].arguments[2])
        bad=O.Step('rewrite',1,((0,0),a==c,None,1),(1,0))
        with self.assertRaises(ValueError):O.Program(goal.context,(bad,),2).run()
        untyped=Y.Goal(O.FactContext(ps),'fact',b*c<=c)
        self.assertEqual(Y.synthesize(untyped,{},g,max_depth=1).status,'no_program_within_depth')
        with self.assertRaises(ValueError):E.at(T.forall(a,T.integers(0,1),a<=b),(2,0))

    def test_learned_factor_and_zero_rules_are_certified(self):
        rules,report,l=train()
        self.assertEqual(report['observations'],4)
        self.assertEqual(sum(r['status']=='certified' for r in report['candidates']),2)
        self.assertEqual(sum(r['status']=='unproved' for r in report['candidates']),4)
        for s in rules:
            self.assertTrue(s.certificate.verify(s.premises,s.equation,True))
            self.assertEqual(s.directions('simplify'),(0,))
        self.assertFalse(l.observe(next(iter(l.examples.values()))[1]))

    def test_repeated_holes_and_capture_free_site_rewrite(self):
        (factor,zero),_,_=train();a,b,c,d=map(T.var,'abcd')
        g=Y.Grammar(rewrites=(factor,))
        ps=(a*b+d*c<=7,)
        target=a*(b+c)<=7
        self.assertEqual(Y.synthesize(Y.Goal(factctx(ps),'fact',target),{},g,max_depth=1).status,'no_program_within_depth')
        ps=(a*b+a*c<=7,);goal=Y.Goal(factctx(ps),'fact',target)
        r=Y.synthesize(goal,{},g,max_depth=1);self.assertEqual(r.status,'proved_fact')
        self.assertEqual(r.path[0][2],(0,))
        proof=O.Program.from_data(json.loads(json.dumps(r.program.to_data())))
        with patch.object(E,'discover',side_effect=AssertionError),patch.object(E.Scheme,'instantiate',side_effect=AssertionError):
            self.assertTrue(R.same(proof.run(),target))
        q=R.decode(json.loads(json.dumps(R.encode(r.query))))
        self.assertTrue(T.evaluate(q,{}));self.assertTrue(T.fast(q)({}))
        self.assertEqual(witness_term(q,{})['witness'][0],r.path)

    def test_conditional_equation_scheme(self):
        a,b,c,x,y,z=map(T.var,'abcxyz');l=E.Learner()
        for ps,q in [((a==b,),a*c==b*c),((x+1==y*y,),(x+1)*(z-2)==y*y*(z-2))]:
            self.assertTrue(l.observe(E.prove(ps,q)))
        rules,report=l.learn();self.assertEqual(len(rules),1)
        rule=rules[0];self.assertEqual(len(rule.premises),1)
        self.assertFalse(rule.directions('simplify'));self.assertEqual(rule.directions('explore'),(0,1))
        g=Y.Grammar(rewrites=rules,rewrite_mode='explore');d=T.var('d')
        ps=(a==b,a*c<=d);target=b*c<=d
        r=Y.synthesize(Y.Goal(factctx(ps),'fact',target),{},g,max_depth=1)
        self.assertEqual(r.status,'proved_fact');self.assertEqual(r.program.steps[0].premises,(1,0))
        q=Y.Goal(factctx(ps[1:]),'fact',target)
        self.assertEqual(Y.synthesize(q,{},g,max_depth=1).status,'no_program_within_depth')
        # The certified reverse direction signs the ideal multiplier correctly.
        eq,cert=rule.instantiate(b*c,(a==b,),1)
        self.assertTrue(R.same(eq,b*c==a*c));self.assertTrue(cert.verify((a==b,),eq))

    def test_cost_query_and_second_round_feedback(self):
        rules,_,_=train();a,b=map(T.var,'ab');expr=a*b+a*0
        g=Y.Grammar(rewrites=rules);r=E.optimize(expr,ctx(a,b),g,max_depth=3)
        self.assertEqual(r['status'],'proved_minimum_within_depth');self.assertEqual(r['initial_cost'],7);self.assertEqual(r['cost'],3)
        self.assertEqual(T.evaluate(R.decode(r['minimum_query']),{}),3)
        self.assertTrue(T.fast(R.decode(r['witness_query']))({}))
        p=O.Program.from_data(r['program']);self.assertTrue(R.same(p.run(),expr==a*b))
        rs,report,generated=second_round(rules)
        self.assertEqual(report['candidates'][0]['status'],'certified')
        q,k=map(T.param,'qk');expr=(q+Fraction(1,3))*(k*k)+(q+Fraction(1,3))*0
        c=ctx(q,k)
        first=E.optimize(expr,c,g,max_depth=2)
        learned=E.optimize(expr,c,Y.Grammar(rewrites=rs),max_depth=2)
        self.assertGreater(first['cost'],learned['cost'])
        self.assertEqual(learned['cost'],E.cost((q+Fraction(1,3))*(k*k)))
        self.assertEqual(len(R.decode(learned['path'])),2) # reflexivity + one learned change

    def test_neutral_representations_can_unlock_reduction(self):
        rules,_=neutral_rules();a=T.var('a');expr=(-a)+a
        self.assertTrue(any(not r.directions('simplify') and r.directions('explore') for r in rules))
        simple=E.optimize(expr,ctx(a),Y.Grammar(rewrites=rules),max_depth=3)
        explore=E.optimize(expr,ctx(a),Y.Grammar(rewrites=rules,rewrite_mode='explore'),max_depth=3)
        self.assertEqual(simple['cost'],E.cost(expr));self.assertEqual(explore['cost'],1)
        self.assertTrue(R.same(R.decode(explore['form']),T.wrap(0)))
        self.assertTrue(R.same(O.Program.from_data(explore['program']).run(),expr==0))
        self.assertEqual(E.optimize(expr,ctx(a),Y.Grammar(rewrites=rules,rewrite_mode='explore'),max_depth=3,max_states=1)['status'],'budget_exhausted')

    def test_no_untyped_representation_or_unproven_candidate(self):
        rules,report,_=train();x=T.var('x');expr=x+0
        self.assertEqual(E.optimize(expr,O.FactContext(()),Y.Grammar(rewrites=rules),max_depth=2)['status'],'no_typed_representation_within_depth')
        failed=[r for r in report['candidates'] if r['status']=='unproved']
        self.assertTrue(any(r['probe']['status']=='counterexample' for r in failed))
        for row in failed:
            if row['probe']['status']=='counterexample':self.assertTrue(T.fast(R.decode(row['probe']['query']))({}))

    def test_representation_requires_derived_type_evidence(self):
        rules,_,_=train();x=T.var('x');domain=T.integers(-3,3)
        c=O.FactContext((T.named('type',T.member(x,domain)),))
        r=E.optimize(x+0,c,Y.Grammar(rewrites=rules),max_depth=3)
        self.assertEqual(r['status'],'proved_minimum_within_depth');self.assertEqual(r['cost'],1)
        p=O.Program.from_data(r['program']);self.assertTrue(R.same(p.run(),x+0==x))
        self.assertTrue(any(s.operation=='unname' for s in p.steps))
        self.assertTrue(any(s.operation=='equation' for s in p.steps))

    def test_feedback_catalog_and_rewrite_bound_integration(self):
        rules,_,_=train();catalog=E.LearningCatalog(E.Library(rules))
        a,b,x,y=map(T.var,'abxy')
        for p,q in ((a,b),(x+1,y*y)):
            r=catalog.optimize(p*q+p*0,ctx(p,q),max_depth=3)
            self.assertEqual(r['status'],'proved_minimum_within_depth')
        self.assertEqual(len(catalog.active.schemes),3)
        from test_lemmas import train as inequalities
        from psolve import termops as TO
        ls,_,_=inequalities()
        s,x=T.var('S'),T.var('x');body=T.forall(x,s,x<=x*x+0)&T.forall(x,s,x*x<=7)
        for size in (2,3):
            domain=T.subsets(T.integers(1,None),size);o=O.UpperBoundObligation.create('S',domain,body)
            self.assertEqual(Y.synthesize(Y.Goal(o),{},Y.Grammar(lemmas=ls)).status,'no_program_within_depth')
            g=Y.Grammar(lemmas=ls,rewrites=rules);r=Y.synthesize(Y.Goal(o),{},g)
            self.assertEqual(r.status,'proved_bound');self.assertEqual(r.certificate.limit,7)
            self.assertTrue(r.certificate.verify(o,{}))
            self.assertTrue(any(s.operation=='rewrite' for s in r.program.steps))
            self.assertTrue(any(s.operation=='algebra' for s in r.program.steps))
            red=TO.SetReduction('S',domain,body);red.procedure_session=Y.ProcedureSession(o,grammar=g)
            self.assertEqual(red.decide({}),size==2)
            cert,meta=red.procedure_session.solve({});self.assertTrue(cert.verify(o,{}))
            self.assertEqual(meta['rewrite_actions'],1);self.assertEqual(meta['lemma_actions'],1)

    def test_portable_catalog_and_forged_rewrite(self):
        rules,_,_=train();lib=E.Library(rules)
        data=json.loads(json.dumps(lib.to_data()));self.assertEqual(E.Library.from_data(data).to_data(),data)
        bad=copy.deepcopy(data);bad['schemes'][0]['simplifying_directions']=[1]
        with self.assertRaises(ValueError):E.Library.from_data(bad)
        bad=copy.deepcopy(data);bad['schemes'][0]['core']['equation']=R.encode(T.Node('hole',0)==T.Node('hole',1))
        with self.assertRaises(ValueError):E.Library.from_data(bad)
        a,b,c=map(T.var,'abc')
        ps=(a*b+a*c<=7,);goal=Y.Goal(factctx(ps),'fact',a*(b+c)<=7)
        p=Y.synthesize(goal,{},Y.Grammar(rewrites=rules),max_depth=1).program
        st=p.steps[0]
        for args in [((1,),*st.arguments[1:]),(st.arguments[0],a*b+a*c==a*(b-c),*st.arguments[2:])]:
            with self.assertRaises(ValueError):O.Program(p.obligation,(O.Step('rewrite',st.source,args,st.premises),),p.result).run()
        with tempfile.TemporaryDirectory() as directory:
            file=Path(directory)/'rewrites.json';file.write_text(json.dumps(data))
            with patch.dict(os.environ,{'PSOLVE_REWRITE_LIBRARY':str(file)}):
                self.assertEqual([r.name for r in Y.configured_grammar().rewrites],[r.name for r in rules])

if __name__=='__main__':unittest.main()
