"""V119 exposed tests: learned composite actions never become unchecked axioms."""
import copy,itertools,json,os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from psolve import macros as M,synthesis as Y,obligations as O,terms as T,reasoning as R,termops as TO
from psolve.evaluate import witness_term

def training_fact(i):
    a,b,x,y=map(T.var,('a','b','x','y'))
    dom=T.wrap(frozenset((1,2)))
    patterns=(lambda a,b:a+b<=5,lambda a,b:a*b<=7,lambda a,b:a-b!=3)
    f=patterns[i]
    ctx=O.FactContext((T.forall(a,dom,T.forall(b,dom,f(a,b))),T.member(x,dom),T.member(y,dom)))
    return Y.Goal(ctx,'fact',f(x,y))

def train_double():
    learner=M.Learner()
    for i in range(3):
        r=Y.synthesize(training_fact(i),{})
        assert r.program and len(r.program.steps)==2
        learner.observe(r.program)
    return learner.promote()

def dependent_context(wrong=False,order=(0,1,2,3)):
    a,b=map(T.var,('u','v'))
    dom=T.wrap(frozenset((1,2,3)))
    inner=T.Node('singleton',a)
    assumptions=(T.forall(a,dom,T.forall(b,inner,a==b)),
                 T.member(2,dom),T.member(3 if wrong else 2,T.Node('singleton',T.wrap(3 if wrong else 2))),
                 T.wrap(True))
    ctx=O.FactContext(tuple(assumptions[i] for i in order))
    return Y.Goal(ctx,'fact',T.wrap(2)==2)

def train_set(i):
    s,a,b,c=map(T.var,('S','a','b','c')); n=T.param('n')
    d=T.subsets(T.integers(1,None),3)
    body=T.forall(a,s,T.member(n,s)) & T.forall(b,s,T.forall(c,s,(c*c+i+1)%b==0))
    return O.UpperBoundObligation.create('S',d,body)

def train_set_macros():
    l=M.Learner()
    for i in range(3):
        r=Y.synthesize(Y.Goal(train_set(i)),{'n':4})
        assert r.certificate
        l.observe(r.program)
    return l.promote()

class Learning(unittest.TestCase):
    def test_promotion_requires_recurrence_and_positive_cost(self):
        l=M.Learner()
        r=Y.synthesize(training_fact(0),{})
        self.assertEqual(l.observe(r.program),1)
        self.assertEqual(l.observe(r.program),0)
        self.assertEqual(l.promote()[0],())
        l.observe(Y.synthesize(training_fact(1),{}).program)
        self.assertEqual(l.promote()[0],()) # 2 uses of 2-step macro merely break even
        l.observe(Y.synthesize(training_fact(2),{}).program)
        macros,report=l.promote()
        self.assertEqual(len(macros),1)
        self.assertEqual(macros[0].arity,3)
        self.assertEqual(report['candidates'][0]['net_call_saving'],1)
        self.assertEqual(macros[0].input_types,('UniversalStatement','MembershipStatement','MembershipStatement'))

    def test_generic_fact_context_and_expanded_proof(self):
        macros,_=train_double()
        goal=dependent_context(order=(3,2,0,1))
        self.assertEqual(Y.synthesize(goal,{},max_depth=1).status,'no_program_within_depth')
        base=Y.synthesize(goal,{},max_depth=2)
        self.assertEqual(base.status,'proved_fact')
        learned=Y.synthesize(goal,{},Y.Grammar(macros=macros),max_depth=1)
        self.assertEqual(learned.status,'proved_fact')
        self.assertEqual(len(learned.path),1)
        self.assertTrue(learned.path[0][0].startswith('learned_'))
        self.assertEqual(len(learned.program.steps),2)
        self.assertTrue(all(st.operation in O.RULES for st in learned.program.steps))
        restored=O.Program.from_data(json.loads(json.dumps(learned.program.to_data())))
        self.assertTrue(R.same(restored.run(),goal.target))
        q=R.decode(json.loads(json.dumps(R.encode(learned.query))))
        self.assertTrue(T.evaluate(q,{})); self.assertTrue(T.fast(q)({}))
        self.assertEqual(witness_term(q,{})['witness'][0],learned.path)

    def test_exact_residual_precondition(self):
        macro=train_double()[0][0]
        ctx=dependent_context(wrong=True).context
        st=Y.initial(ctx)
        ds=st.descriptors; keys=tuple(O.key(t) for t in st.facts)
        static=T.fast(macro.applicability(exact=False))({'descriptors':ds,'fact_keys':keys})
        self.assertIn((0,1,2),static)
        self.assertNotIn((0,1,2),M.choices(macro,ds,keys))
        with self.assertRaises(ValueError):macro.expand(tuple(st.facts[i] for i in (0,1,2)))
        result=Y.synthesize(dependent_context(wrong=True),{},Y.Grammar(macros=(macro,)),max_depth=1)
        self.assertEqual(result.status,'no_program_within_depth')

    def test_proof_kernel_rejects_forged_declaration(self):
        macro=train_double()[0][0]
        data=macro.to_data()
        restored=M.Macro.from_data(json.loads(json.dumps(data)))
        self.assertEqual(restored.name,macro.name)
        for field,value in [('name','fake'),('input_types',['Statement']*3),('applicability',R.encode(T.wrap(True)))]:
            bad=copy.deepcopy(data);bad[field]=value
            with self.assertRaises(ValueError):M.Macro.from_data(bad)
        with self.assertRaises(ValueError):M.Macro(2,(('instantiate_one',0,9),('unname',2,0)))
        with self.assertRaises(ValueError):M.Macro(2,(('conjunct',0,0),('substitute',2,1)))
        with self.assertRaises(ValueError):M.Macro(2,(('conjunct',0,0),('conjunct',1,1)))

    def test_input_permutation_transfer(self):
        macros,_=train_double()
        for order in itertools.permutations(range(4)):
            goal=dependent_context(order=order)
            r=Y.synthesize(goal,{},Y.Grammar(macros=macros),max_depth=1)
            self.assertEqual(r.status,'proved_fact')
            self.assertTrue(R.same(r.program.run(),goal.target))

    def test_learned_grammar_ablation_and_macro_only(self):
        macros,_=train_double();g=Y.Grammar(macros=macros)
        self.assertEqual(g.without('instantiate_one').macros,())
        goal=dependent_context()
        r=Y.synthesize(goal,{},Y.Grammar((),macros),max_depth=1)
        self.assertEqual(r.status,'proved_fact')
        self.assertEqual(len(r.program.steps),2)

    def test_set_proof_mining_and_integration(self):
        macros,report=train_set_macros()
        self.assertTrue(macros and any(len(m.code)>=3 for m in macros))
        s,a,b,c=map(T.var,('S','a','b','c'));n=T.param('n')
        d=T.subsets(T.integers(1,None),3)
        body=T.forall(a,s,T.member(n,s)) & T.forall(b,s,T.forall(c,s,c*c%b==0))
        o=O.UpperBoundObligation.create('S',d,body)
        base=Y.synthesize(Y.Goal(o),{'n':4})
        learned=Y.synthesize(Y.Goal(o),{'n':4},Y.Grammar(macros=macros))
        self.assertTrue(learned.certificate.verify(o,{'n':4}))
        self.assertLess(len(learned.path),len(base.path))
        self.assertTrue(any(a[0].startswith('learned_') for a in learned.path))
        with tempfile.TemporaryDirectory() as directory:
            file=Path(directory)/'library.json';file.write_text(json.dumps(M.MacroLibrary(macros).to_data()))
            with patch.dict(os.environ,{'PSOLVE_SYMBOLIC_LIBRARY':str(file)}):
                red=TO.SetReduction('S',d,body)
                self.assertTrue(red.decide({'n':4}))
                cert,meta=red.procedure_session.solve({'n':5})
                self.assertEqual(meta['status'],'reused_program')
                self.assertEqual(cert.limit,25)

    def test_catalog_learns_across_solve_sessions(self):
        catalog=M.LearningCatalog()
        for i in range(3):
            session=Y.ProcedureSession(train_set(i),catalog=catalog)
            c,r=session.solve({'n':4})
            self.assertTrue(c and c.verify())
        self.assertTrue(catalog.active.macros)
        o=train_set(5)
        session=Y.ProcedureSession(o,catalog=catalog)
        c,r=session.solve({'n':4})
        self.assertTrue(c and c.verify())
        self.assertTrue(any(a[0].startswith('learned_') for a in R.decode(r['path'])))

    def test_macro_library_roundtrip_and_tampering(self):
        macros,_=train_double();lib=M.MacroLibrary(macros)
        data=json.loads(json.dumps(lib.to_data()))
        self.assertEqual(M.MacroLibrary.from_data(data).macros[0].name,macros[0].name)
        data['macros'][0]['return_condition']='unconditional theorem'
        with self.assertRaises(ValueError):M.MacroLibrary.from_data(data)

if __name__=='__main__':unittest.main()
