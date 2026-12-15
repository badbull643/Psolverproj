"""V120: mathematical statements, sign obligations and independent replay."""
import copy,itertools,json,os,tempfile,unittest,random
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch
from psolve import lemmas as L,terms as T,reasoning as R,obligations as O,synthesis as Y,macros as M
from psolve.evaluate import witness_term

def context(ps): return O.FactContext(ps,L.symbols(ps))
def goal(ps,target): return Y.Goal(context(ps),'fact',target)
def train():
    a,b,c,x,y,z=map(T.var,'abcxyz')
    obs=(((a<=b,),2*a<=2*b),
         ((x+1<=y*y,),3*(x+1)<=3*(y*y)),
         ((a<=b,b<=c),a<=c),
         ((x+2<=y*y,y*y<=z-1),x+2<=z-1))
    l=L.Learner()
    for ps,target in obs:
        p=L.prove(ps,target)
        assert p and R.same(p.run(),target)
        assert l.observe(p)
    ls,audit=l.learn()
    assert len(ls)==2
    return ls,audit,l

def second_round(ls):
    a,b,c,k=map(T.var,'abck')
    x,y,z,m=map(T.var,'xyzm')
    rows=((a,b,c,k),(x+2, y*y, z-1, m+3))
    l=L.Learner(); outcomes=[]
    for a,b,c,k in rows:
        g=goal((a<=b,b<=c,0<=k),k*a<=k*c)
        r=Y.synthesize(g,{},Y.Grammar(lemmas=ls),max_depth=2)
        assert r.program and len(r.path)==2 and l.observe(r.program)
        outcomes.append(r)
    promoted,report=l.learn()
    assert len(promoted)==1
    return promoted,report,outcomes

class Lemmas(unittest.TestCase):
    def test_polynomial_normalization_agrees_with_exact_term_evaluator(self):
        rng=random.Random(120); x,y=map(T.var,'xy')
        def term(depth):
            if not depth: return rng.choice((x,y,T.wrap(Fraction(rng.randrange(-3,4),rng.randrange(1,4)))))
            a,b=term(depth-1),term(depth-1)
            return rng.choice((a+b,a-b,a*b,-a))
        for _ in range(100):
            t=term(3); p=L.poly(t); env={n:Fraction(rng.randrange(-5,6),rng.randrange(1,4)) for n in ('x','y')}
            value=Fraction(0)
            for mono,c in p.items():
                for atom in mono: c*=T.evaluate(R.decode(json.loads(atom)),env)
                value+=c
            self.assertEqual(T.evaluate(t,env),value)
            self.assertEqual(T.fast(t)(env),value)

    def test_transitivity_and_scaling_are_learned_as_statements(self):
        ls,report,_=train()
        self.assertEqual(report['observations'],4)
        self.assertEqual([r['status'] for r in report['candidates']],['guard_repaired','certified'])
        scale,trans=ls
        self.assertTrue(R.same(scale.premises[1],0<=T.Node('hole',2)))
        self.assertTrue(R.same(trans.conclusion,T.Node('hole',0)<=T.Node('hole',2)))
        self.assertTrue(trans.certificate.verify(trans.premises,trans.conclusion,True))
        self.assertEqual(len(L.hole_ids(trans.conclusion)),2)
        self.assertTrue(all(p.op=='le' for p in scale.premises))

    def test_countermodel_is_a_real_term_witness(self):
        _,report,_=train()
        probe=report['candidates'][0]['unrestricted_probe']
        self.assertEqual(probe['status'],'counterexample')
        a,b,k=(probe['assignment'][str(i)] for i in range(3))
        self.assertTrue(a<=b and k*a>k*b)
        query=R.decode(probe['query'])
        self.assertTrue(T.evaluate(query,{})); self.assertTrue(T.fast(query)({}))
        self.assertTrue(witness_term(query,{})['value'])

    def test_guard_must_be_established_and_match(self):
        (scale,_),_,_=train()
        x,y,k,m=map(T.var,'xykm')
        g=Y.Grammar(lemmas=(scale,))
        for ps in [(x<=y,), (x<=y,k<=0), (x<=y,0<=m)]:
            r=Y.synthesize(goal(ps,k*x<=k*y),{},g,max_depth=1)
            self.assertEqual(r.status,'no_program_within_depth')
        r=Y.synthesize(goal((x<=y,0<=k),k*x<=k*y),{},g,max_depth=1)
        self.assertEqual(r.status,'proved_fact')
        self.assertTrue(R.same(r.program.run(),k*x<=k*y))
        with self.assertRaises(ValueError): scale.instantiate((x<=y,k<=0))

    def test_strict_guard_and_zero_case(self):
        a,b,x,y,k=map(T.var,'abxyk')
        l=L.Learner()
        for ps,out in [((a<b,),2*a<2*b),((x+1<y,),3*(x+1)<3*y)]:
            l.observe(L.prove(ps,out))
        ls,report=l.learn()
        self.assertEqual(len(ls),1)
        self.assertEqual(report['candidates'][0]['status'],'guard_repaired')
        self.assertEqual(ls[0].premises[-1].op,'lt')
        g=Y.Grammar(lemmas=ls)
        self.assertEqual(Y.synthesize(goal((x<y,0<=k),k*x<k*y),{},g,max_depth=1).status,'no_program_within_depth')
        self.assertEqual(Y.synthesize(goal((x<y,0<k),k*x<k*y),{},g,max_depth=1).status,'proved_fact')
        self.assertIsNone(L.discover((x<y,),0*x<0*y))
        self.assertIsNotNone(L.discover((x<y,),0*x<=0*y))

    def test_exact_rational_types_are_explicit(self):
        ls,_,_=train()
        x,y,k=map(T.var,'xyk'); ps=(x<=y,0<=k)
        target=k*x<=k*y
        untyped=Y.Goal(O.FactContext(ps),'fact',target)
        self.assertEqual(Y.synthesize(untyped,{},Y.Grammar(lemmas=ls),max_depth=1).status,'no_program_within_depth')
        good=Y.synthesize(goal(ps,target),{},Y.Grammar(lemmas=ls),max_depth=1).program
        forged=O.Program(O.FactContext(ps),good.steps,good.result)
        with self.assertRaisesRegex(ValueError,'sort'): forged.run()
        mixed=O.FactContext(ps,(('var','x'),('param','x')))
        with self.assertRaises(ValueError): mixed.validate()
        for t in (T.wrap(True),T.var('x')/2,T.var('x')**2):
            with self.assertRaises(ValueError): L.poly(t)

    def test_fresh_compound_terms_and_permuted_premises(self):
        ls,_,_=train()
        x,y,z,k=map(T.param,'xyzk')
        a=x+Fraction(1,3); b=y*y; c=z-7; factor=k+Fraction(1,2)
        for order in itertools.permutations((a<=b,b<=c,T.wrap(True))):
            q=goal(order,a<=c)
            r=Y.synthesize(q,{},Y.Grammar(lemmas=ls),max_depth=1)
            self.assertEqual(r.status,'proved_fact')
            self.assertTrue(R.same(r.program.run(),q.target))
        for order in itertools.permutations((a<=c,0<=factor,T.wrap(True))):
            q=goal(order,factor*a<=factor*c)
            r=Y.synthesize(q,{},Y.Grammar(lemmas=ls),max_depth=1)
            self.assertEqual(r.status,'proved_fact')
            self.assertTrue(R.same(r.program.run(),q.target))

    def test_portable_program_replay_independent_of_search_and_library(self):
        ls,_,_=train()
        x,y,k=map(T.var,'xyk'); q=goal((x<=y,0<=k),k*x<=k*y)
        self.assertEqual(Y.synthesize(q,{},max_depth=3).status,'no_program_within_depth')
        r=Y.synthesize(q,{},Y.Grammar(lemmas=ls),max_depth=1)
        data=json.loads(json.dumps(r.program.to_data())); restored=O.Program.from_data(data)
        with patch.object(L,'discover',side_effect=AssertionError),patch.object(L.Lemma,'instantiate',side_effect=AssertionError):
            self.assertTrue(R.same(restored.run(),q.target))
        query=R.decode(json.loads(json.dumps(R.encode(r.query))))
        self.assertTrue(T.evaluate(query,{})); self.assertTrue(T.fast(query)({}))
        self.assertEqual(witness_term(query,{})['witness'][0],r.path)

    def test_tampered_certificate_or_schema_fails(self):
        ls,_,_=train(); scale=ls[0]; data=scale.to_data()
        for field,value in [('name','fake'),('applicability',R.encode(T.wrap(True)))]:
            bad=copy.deepcopy(data); bad[field]=value
            with self.assertRaises(ValueError): L.Lemma.from_data(bad)
        bad=copy.deepcopy(data);bad['core']['premises']=R.encode(scale.premises[:1])
        with self.assertRaises(ValueError): L.Lemma.from_data(bad)
        x,y,k=map(T.var,'xyk'); q=goal((x<=y,0<=k),k*x<=k*y)
        p=Y.synthesize(q,{},Y.Grammar(lemmas=ls),max_depth=1).program
        st=p.steps[0]
        wrongs=(O.Step('algebra',0,(q.target,L.canonical(L.Certificate((T.wrap(-1),T.wrap(0)),Fraction(0)).to_data())),st.premises),
                O.Step('algebra',0,st.arguments,(0,0)),
                O.Step('algebra',0,(k*y<=k*x,st.arguments[1]),st.premises))
        for st in wrongs:
            with self.assertRaises(ValueError): O.Program(p.obligation,(st,),p.result).run()

    def test_unproved_candidate_stays_out_of_library(self):
        a,b,x,y=map(T.var,'abxy')
        l=L.Learner()
        for ps,out in [((a<=b,),a+2<=b+3),((x<=y,),x+5<=y+7)]:
            p=L.prove(ps,out); self.assertTrue(l.observe(p)); self.assertFalse(l.observe(p))
        ls,report=l.learn()
        self.assertFalse(ls)
        self.assertEqual(report['candidates'][0]['status'],'unproved')
        self.assertEqual(report['candidates'][0]['unrestricted_probe']['status'],'counterexample')

    def test_second_round_learns_from_own_proof_programs(self):
        ls,_,_=train()
        more,report,outcomes=second_round(ls)
        l=more[0]
        self.assertTrue(l.certificate.verify(l.premises,l.conclusion,True))
        self.assertEqual(report['candidates'][0]['status'],'certified')
        self.assertEqual(len(l.premises),3)
        self.assertTrue(all(len(r.program.steps)==2 for r in outcomes))
        a,b,c,k=map(T.var,'ABCK')
        q=goal((0<=k,a<=b,b<=c),k*a<=k*c)
        base=Y.synthesize(q,{},Y.Grammar(lemmas=ls),max_depth=1)
        self.assertEqual(base.status,'no_program_within_depth')
        r=Y.synthesize(q,{},Y.Grammar(lemmas=more),max_depth=1)
        self.assertEqual(r.status,'proved_fact')
        self.assertEqual(len(r.program.steps),1)
        self.assertTrue(R.same(r.program.run(),q.target))
        self.assertFalse(M.mine(r.program)) # not mislabeled as primitive macro code

    def test_mixed_logical_macro_and_lemma(self):
        ls,_,_=train()
        u,v,x,y,k=map(T.var,'uvxyk'); dom=T.wrap(frozenset((1,2,3)))
        learner=M.Learner()
        for i in range(3):
            ps=(T.forall(u,dom,T.forall(v,dom,u+v<=i+7)),T.member(x,dom),T.member(y,dom))
            r=Y.synthesize(Y.Goal(O.FactContext(ps),'fact',x+y<=i+7),{})
            learner.observe(r.program)
        macros,_=learner.promote()
        self.assertTrue(macros)
        ps=(T.forall(u,dom,T.forall(v,dom,u<=v+10)),T.member(x,dom),T.member(y,dom),0<=k)
        q=Y.Goal(O.FactContext(ps,L.symbols((x,y,k))),'fact',k*x<=k*(y+10))
        r=Y.synthesize(q,{},Y.Grammar(macros=macros,lemmas=ls),max_depth=2)
        self.assertEqual(r.status,'proved_fact')
        self.assertEqual(len(r.path),2)
        self.assertTrue(any(a[0].startswith('learned_') for a in r.path))
        self.assertTrue(any(a[0].startswith('lemma_') for a in r.path))
        self.assertEqual(len(r.program.steps),3)
        self.assertTrue(R.same(r.program.run(),q.target))
        self.assertTrue(M.mine(r.program)) # underlying logical slice remains learnable

    def test_observation_alignment_and_permutation_deduplication(self):
        a,b,c,x,y,z=map(T.var,'abcxyz')
        l=L.Learner()
        self.assertTrue(l.observe(L.prove((a<=b,b<=c),a<=c)))
        self.assertFalse(l.observe(L.prove((b<=c,a<=b),a<=c)))
        self.assertTrue(l.observe(L.prove((y*y<=z-1,x+2<=y*y),x+2<=z-1)))
        ls,report=l.learn()
        self.assertEqual(len(ls),1)
        self.assertEqual(report['candidates'][0]['alignment'],[1,0])
        self.assertEqual(report['candidates'][0]['alignments_tried'],2)
        self.assertTrue(R.same(ls[0].conclusion,T.Node('hole',0)<=T.Node('hole',2)))

    def test_bound_solver_uses_learned_mathematical_consequence(self):
        ls,_,_=train()
        s,x=T.var('S'),T.var('x'); body=T.forall(x,s,x<=x*x)&T.forall(x,s,x*x<=7)
        from psolve import termops as TO
        for k in (2,3):
            domain=T.subsets(T.integers(1,None),k)
            o=O.UpperBoundObligation.create('S',domain,body)
            self.assertEqual(Y.synthesize(Y.Goal(o),{}).status,'no_program_within_depth')
            g=Y.Grammar(lemmas=ls)
            r=Y.synthesize(Y.Goal(o),{},g)
            self.assertEqual(r.status,'proved_bound')
            self.assertEqual(r.certificate.limit,7)
            self.assertTrue(O.BoundCertificate.from_data(r.certificate.to_data()).verify(o,{}))
            self.assertEqual(len(r.program.steps),5)
            self.assertEqual([p['construction']['status'] for p in Y.requirements(r,{},g)],['proved_fact','proved_fact'])
            red=TO.SetReduction('S',domain,body)
            red.procedure_session=Y.ProcedureSession(o,grammar=g)
            self.assertEqual(red.decide({}),k==2)
            cert,meta=red.procedure_session.solve({})
            self.assertTrue(cert.verify(o,{}));self.assertEqual(meta['lemma_actions'],1)

    def test_necessity_audit_for_own_lemmas(self):
        ls,_,_=train()
        for lemma in ls:
            rows=L.audit_premises(lemma)
            self.assertEqual(len(rows),len(lemma.premises))
            self.assertTrue(all(r['status']=='necessary_counterexample' for r in rows))
            for row in rows: self.assertTrue(T.fast(R.decode(row['probe']['query']))({}))

    def test_feedback_catalog_uses_verified_generated_proofs(self):
        ls,_,_=train(); catalog=L.LearningCatalog(L.Library(ls))
        self.assertEqual(len(catalog.active.lemmas),2)
        a,b,c,k,x,y,z,m=map(T.var,'abckxyzm')
        for aa,bb,cc,kk in ((a,b,c,k),(x+2,y*y,z-1,m+3)):
            q=goal((aa<=bb,bb<=cc,0<=kk),kk*aa<=kk*cc)
            r=catalog.solve(q,{},max_depth=2)
            self.assertEqual(r.status,'proved_fact')
        self.assertEqual(len(catalog.active.lemmas),3)
        q=goal((a<=b,b<=c,0<=k),k*a<=k*c)
        self.assertEqual(catalog.solve(q,{},max_depth=1).status,'proved_fact')

    def test_catalog_roundtrip_and_ablation(self):
        ls,_,_=train(); lib=L.Library(ls)
        data=json.loads(json.dumps(lib.to_data()))
        self.assertEqual(L.Library.from_data(data).to_data(),lib.to_data())
        self.assertFalse(Y.Grammar(lemmas=ls).without('algebra').lemmas)
        self.assertEqual(len(Y.Grammar(lemmas=ls).without(ls[0].name).lemmas),1)
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'lemmas.json';path.write_text(json.dumps(data))
            with patch.dict(os.environ,{'PSOLVE_LEMMA_LIBRARY':str(path)}):
                self.assertEqual([l.name for l in Y.configured_grammar().lemmas],[l.name for l in ls])

if __name__=='__main__': unittest.main()
