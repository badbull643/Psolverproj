"""Exposed V118 experiments on the engine's own procedure construction."""
import json, copy, unittest, itertools
from unittest.mock import patch
from psolve import synthesis as Y, obligations as O, terms as T, reasoning as R, spaces as S, termops as TO
from psolve.evaluate import witness_term

def derived(names=('S','a','b','c','n'),k=3):
    s,a,b,c=map(T.var,names[:4]);n=T.param(names[4])
    d=T.subsets(T.integers(1,None),k)
    body=T.forall(a,s,T.member(n,s)) & T.forall(b,s,T.forall(c,s,c*c%b==0))
    return O.UpperBoundObligation.create(names[0],d,body)

class Synthesis(unittest.TestCase):
    def test_actual_term_problem_no_v117_closure(self):
        o=derived()
        with patch('psolve.obligations.ProofSpace',side_effect=AssertionError('must not do V117 closure')):
            result=Y.synthesize(Y.Goal(o),{'n':4})
            self.assertEqual(result.status,'proved_bound')
            self.assertEqual(result.certificate.limit,16)
            self.assertEqual(len(result.path),5)
            self.assertTrue(result.certificate.verify(o,{'n':4}))
            red=TO.SetReduction('S',o.domain,o.body)
            self.assertTrue(red.decide({'n':4}))
            self.assertFalse(red.decide({'n':1}))

    def test_portable_query_and_both_evaluators(self):
        o=derived(); q=Y.query(Y.Goal(o),{'n':4})
        decoded=R.decode(json.loads(json.dumps(R.encode(q))))
        self.assertTrue(R.same(q,decoded))
        self.assertFalse(any(t.op=='opaque' for t in T.walk(decoded)))
        self.assertTrue(T.evaluate(decoded,{}))
        self.assertTrue(T.fast(decoded)({}))
        r=witness_term(decoded,{})
        self.assertTrue(r['value'])
        self.assertEqual(len(r['witness'][0]),5)

    def test_mixed_context_cannot_satisfy_return(self):
        o=derived()
        other=O.UpperBoundObligation.create('S',o.domain,T.Or(*o.body.args))
        q1=Y.query(Y.Goal(o),{'n':4})
        q2=Y.query(Y.Goal(other),{'n':4})
        mixed=T.exists(q1.args[0],q1.args[1],q2.args[2])
        self.assertFalse(T.fast(mixed)({}))
        self.assertFalse(T.evaluate(mixed,{}))

    def test_depth_and_budget_not_false_mathematics(self):
        o=derived()
        no=Y.synthesize(Y.Goal(o),{'n':4},max_depth=4)
        yes=Y.synthesize(Y.Goal(o),{'n':4},max_depth=5)
        capped=Y.synthesize(Y.Goal(o),{'n':4},max_states=1)
        self.assertEqual(no.status,'no_program_within_depth')
        self.assertEqual(yes.status,'proved_bound')
        self.assertEqual(capped.status,'budget_exhausted')
        self.assertIsNone(capped.certificate)

    def test_action_requirements_reposed_as_fact_goals(self):
        o=derived(); result=Y.synthesize(Y.Goal(o),{'n':4})
        rows=Y.requirements(result,{'n':4})
        self.assertEqual(len(rows),1)
        r=rows[0]
        self.assertEqual(r['display'],'member(n, S)')
        self.assertEqual(r['construction']['status'],'proved_fact')
        program=O.Program.from_data(r['construction']['program'])
        self.assertTrue(R.same(program.run(),R.decode(r['premise'])))
        self.assertEqual(len(program.steps),2)

    def test_grammar_ablation(self):
        o=derived()
        for op in ('conjunct','instantiate_one'):
            r=Y.synthesize(Y.Goal(o),{'n':4},Y.Grammar().without(op))
            self.assertEqual(r.status,'no_program_within_depth')
        r=Y.synthesize(Y.Goal(o),{'n':4},Y.Grammar().without('unname'))
        self.assertEqual(r.status,'proved_bound')

    def test_tighter_target_is_constraint(self):
        s,a=map(T.var,('S','a'))
        o=O.UpperBoundObligation.create('S',T.subsets(T.integers(1,None),2),T.forall(a,s,(a<=20)&(a<=7)))
        r=Y.synthesize(Y.Goal(o,'upper_bound',7),{})
        self.assertEqual(r.status,'proved_bound')
        self.assertEqual(r.certificate.limit,7)

    def test_refutable_return_goal(self):
        o=derived()
        refute=Y.diagnose(Y.Goal(o,'upper_bound',3),{'n':4},16)
        self.assertEqual(refute['status'],'refuted_target')
        m=O.Countermodel.from_data(refute['countermodel_probe']['model'])
        self.assertTrue(m.verify(o,{'n':4}))
        self.assertEqual(m.set_value,frozenset((4,8,16)))
        limited=Y.diagnose(Y.Goal(o,'upper_bound',3),{'n':4},3)
        self.assertEqual(limited['status'],'unresolved')
        self.assertEqual(Y.diagnose(Y.Goal(o,'upper_bound',16),{'n':4},16)['status'],'constructed')

    def test_template_transport_and_revalidation(self):
        a=derived(); r=Y.synthesize(Y.Goal(a),{'n':4})
        t=Y.ProgramTemplate.from_data(json.loads(json.dumps(Y.ProgramTemplate(r.path,Y.Grammar()).to_data())))
        self.assertEqual(t.instantiate(Y.Goal(a),{'n':5}).limit,25)
        self.assertIsNone(t.instantiate(Y.Goal(a),{'n':0}))
        b=derived(('U','x','y','z','m'))
        c=t.instantiate(Y.Goal(b),{'m':6})
        self.assertEqual(c.limit,36)
        self.assertTrue(c.verify(b,{'m':6}))
        self.assertIsNone(t.instantiate(Y.Goal(b,'upper_bound',7),{'m':6}))
        malformed=Y.ProgramTemplate(r.path[:-1]+(('instantiate_one',3,0),),Y.Grammar())
        self.assertIsNone(malformed.instantiate(Y.Goal(a),{'n':4}))
        disj=O.UpperBoundObligation.create('S',a.domain,T.Or(*a.body.args))
        self.assertIsNone(t.instantiate(Y.Goal(disj),{'n':4}))

    def test_declarative_applicability_and_premises(self):
        s,z,x=map(T.var,('S','Z','x')); d=T.subsets(T.integers(1,None),2)
        o=O.UpperBoundObligation.create('S',d,T.member(5,z)&T.forall(x,s,x<=5))
        st=Y.initial(o)
        st=Y.apply_action(st,('conjunct',0,0),Y.Grammar())
        st=Y.apply_action(st,('conjunct',0,1),Y.Grammar())
        self.assertNotIn(('instantiate_one',3,2),list(Y.operands(st,Y.Grammar())))
        self.assertIn(('instantiate_one',3,1),list(Y.operands(st,Y.Grammar())))
        with self.assertRaises(ValueError): Y.apply_action(st,('instantiate_one',3,2),Y.Grammar())
        bad=copy.deepcopy(Y.Grammar().to_data()); bad['rules'][0]['applicability']=R.encode(T.wrap(True))
        with self.assertRaises(ValueError): Y.Grammar.from_data(bad)

    def test_session_reuse_and_explicit_check(self):
        o=derived(); ss=Y.ProcedureSession(o)
        c,meta=ss.solve({'n':4})
        self.assertEqual(meta['status'],'proved_bound')
        with patch('psolve.synthesis.synthesize',side_effect=AssertionError('do not regenerate')):
            c,meta=ss.solve({'n':7})
        self.assertEqual(meta['status'],'reused_program')
        self.assertEqual(c.limit,49)
        self.assertTrue(c.verify(o,{'n':7}))

    def test_state_quotient_against_unquotiented_paths(self):
        o=derived(); g=Y.Grammar(); goal=Y.Goal(o,'fact',T.member(T.param('n'),T.var('S')))
        q=Y.program_space(json.dumps(o.to_data()),json.dumps(g.to_data()),4,4096)
        q.state_key=None
        # baseline without state merging; the evaluator scans both domains.
        from psolve.evaluate import scan_exists
        r=scan_exists(q,lambda item:Y.result_for(goal,item[1],{'n':4}) is not None)
        a=Y.synthesize(goal,{'n':4},max_depth=4)
        self.assertTrue(r['value'])
        self.assertEqual(len(a.path),len(r['witness'][0]))
        self.assertEqual(a.status,'proved_fact')

    def test_countermodel_guided_bound_refinement(self):
        s,a=map(T.var,('S','a'))
        o=O.UpperBoundObligation.create('S',T.subsets(T.integers(1,None),2),
            T.forall(a,s,a<=20) & T.forall(a,s,T.named('stronger',a<=7)))
        report=Y.refine_bound(o,{})
        self.assertEqual(report['trace'][0]['synthesis']['certificate']['limit'],20)
        self.assertEqual(report['status'],'tight_bound')
        c=Y.TightBound.from_data(json.loads(json.dumps(report['tight'])))
        self.assertEqual(c.upper.limit,7)
        self.assertEqual(c.witness.member,7)
        self.assertTrue(c.verify())
        bad=copy.deepcopy(report['tight']); bad['witness']['member']=6
        self.assertFalse(Y.TightBound.from_data(bad).verify())

    def test_generic_path_domain_nonproof(self):
        from psolve.evaluate import scan_exists
        domain=S.DependentPaths(0,lambda x:((1,x+1),(2,x+2)),3,50,state_key=lambda x:x)
        r=scan_exists(domain,lambda item:item[1]==5)
        self.assertTrue(r['value'])
        self.assertEqual(len(r['witness'][0]),3)
        with self.assertRaises(S.SearchIncomplete):
            list(S.DependentPaths(0,lambda x:((1,x+1),),4,1))

if __name__=='__main__':unittest.main()
