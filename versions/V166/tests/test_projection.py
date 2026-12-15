import copy,itertools,unittest
from unittest.mock import patch
from psolve import projection as P,terms as T,reasoning as R,structure as S,spaces as SP
from psolve.spec import Spec
from projection_experiment import path

class ProjectionTests(unittest.TestCase):
    def make(self,name,params,cap=600000):
        s=Spec(str(path(name)));return s,P.projection(P.descriptor(s.term,params),cap)
    def test_exhaustive_literal_equivalence(self):
        for name,params in [('C04',{'dim':2,'mod':3}),('C01',{'size':3}),('directed_gap',{'N':8}),('repeat_unary',{'N':7})]:
            s,c=self.make(name,params)
            self.assertTrue(c['complete']);g=R.decode(c['ground']);edges=[r['mask'] for r in c['conflicts']]
            for x in s.space(params):
                m=sum(1<<i for i,e in enumerate(g) if e in x)
                self.assertEqual(s.holds(x,params),not any(e&m==e for e in edges))
    def test_repeated_variables_create_unary_conflict(self):
        s,c=self.make('repeat_unary',{'N':10});self.assertEqual([r['mask'].bit_count() for r in c['conflicts']],[1,1,1])
        r=P.solve(c);self.assertEqual((r['lower'],r['upper']),(7,7));self.assertTrue(P.verify_result(c,r))
    def test_directional_predicate_not_symmetrized(self):
        s,c=self.make('directed_gap',{'N':8})
        self.assertTrue(c['complete']);self.assertEqual(len(c['conflicts']),6)
        self.assertTrue(P.verify_result(c,P.solve(c)))
    def test_count_exact_against_literal(self):
        s,c=self.make('C08',{'board':4,'queens':4});r=P.solve(c)
        self.assertEqual(r['lower'],sum(s.holds(x,{'board':4,'queens':4}) for x in s.space({'board':4,'queens':4})))
        self.assertEqual(r['lower'],r['upper']);self.assertTrue(P.verify_result(c,r))
    def test_partial_projection_relaxation_never_fake_exact(self):
        s,c=self.make('C04',{'dim':2,'mod':3},1);self.assertFalse(c['complete'])
        r=P.solve(c);self.assertEqual(r['status'],'bounded_unresolved');self.assertLessEqual(r['lower'],4);self.assertGreaterEqual(r['upper'],4)
        self.assertTrue(P.verify_result(c,r))
    def test_budgeted_search_bound_and_count_bound(self):
        _,c=self.make('C04',{'dim':3,'mod':3});r=P.solve(c,node_cap=1)
        self.assertEqual(r['status'],'bounded_unresolved');self.assertLessEqual(r['search']['expanded'],1);self.assertTrue(P.verify_result(c,r))
        _,c=self.make('C08',{'board':4,'queens':4});r=P.solve(c,count_cap=10)
        self.assertEqual(r['status'],'bounded_unresolved');self.assertLessEqual(r['lower'],2);self.assertGreaterEqual(r['upper'],2)
    def test_forged_complete_and_conflict_and_upper(self):
        _,c=self.make('C04',{'dim':2,'mod':3})
        bad=copy.deepcopy(c);bad['conflicts']=bad['conflicts'][:-1]
        with self.assertRaises(ValueError):P.verify_result(bad,P.solve(bad),False)
        bad=copy.deepcopy(c);bad['conflicts'][0]['assignment'][0]=9999
        with self.assertRaises(ValueError):P.check_projection(bad)
        r=P.solve(c);r['upper']+=1
        with self.assertRaises(ValueError):P.verify_result(c,r)
    def test_out_of_scope_abstains(self):
        for n in ('C02','C05','C06','C11','O12'):
            s=Spec(str(path(n)))
            with self.assertRaises(P.Unsupported):P.projection(P.descriptor(s.term,s.params))
    def test_empty_ground_and_duplicate_binder(self):
        x,s=T.var('x'),T.var('s')
        t=T.maximum(s,T.subsets(T.integers(1,0)),T.card(s),T.forall(x,s,x<0));c=P.projection(P.descriptor(t,{}))
        self.assertEqual(P.solve(c)['upper'],0)
        t=T.maximum(s,T.subsets(T.integers(1,3)),T.card(s),T.forall(x,s,T.forall(x,s,x<0)))
        with self.assertRaises(P.Unsupported):P.projection(P.descriptor(t,{}))
    def test_undefined_reversed_assignment_not_hidden_by_known_conflict(self):
        x,y,s=map(T.var,('x','y','s'))
        body=T.if_(x==y,True,T.if_(x<y,False,1//(x-2)==0))
        t=T.maximum(s,T.subsets(T.integers(1,2)),T.card(s),T.forall(x,s,T.forall(y,s,body)))
        with self.assertRaises(P.Unsupported):P.projection(P.descriptor(t,{}))
    def test_probe_completion_not_reported_after_timeout(self):
        class Spec_:
            def holds(self,x,p):return True
        # entry, each arity start and inner loop; stop during arity 2.
        with patch('psolve.structure.time.time',side_effect=iter([0,0,0,0,0,2])):
            r=S.learn_forbidden(Spec_(),{},SP.Subsets((1,2,3)),1,max_size=2)
        self.assertEqual(r['stopped_at_size'],2)
        self.assertEqual(r['max_size_probed'],1)
if __name__=='__main__':unittest.main()
