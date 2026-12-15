import unittest,copy
from itertools import product
from psolve import compose_agenda as A,terms as T,reasoning as R
from compose_agenda_experiment import ctx,read,FIXTURE,path
from psolve.spec import Spec
# Engineering control programs. Search in the frozen experiment receives
# no program body, only typed roots, action catalogue and literal targets.
ROWS=('image_rows',('collect_rows','rows',('not_ordered_test','row_test')),('image_index','indices','coordinate'))
FIBER=('image_fiber','outer_domain',('collect_fiber','element_domain','fiber_test'))
def minimum(x):return ('collect_family',x,('not_row_filter',('exists_other',x,'smaller')))
U=('forall_family',minimum(ROWS),('exists_element',('not_element_test','member')))
F=('forall_family',minimum(FIBER),('exists_element','member'))
class CompositionAgendaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.f=read(FIXTURE)
    def c(self,n,p):return ctx(dict(encoding=n,parameters=p),self.f)
    def test_open_typed_steps_and_distilled_sharing(self):
        c=self.c('directed_gap',{'N':6});p=A.distill(c,U)
        expr,t=A.execute(c,p);self.assertEqual(expr,U)
        self.assertEqual(len(R.decode(p['body']['code'])),10)
        self.assertEqual(len(A.op_cost(U)),10)
        # Correct call of ordinary evaluator (above construction is a function)
        self.assertTrue(T.fast(A.C.relation(c.source,A.C.replace_condition(c.source,t)))(c.parameters))
    def test_dag_name_reusable_across_arities(self):
        a=self.c('directed_gap',{'N':6});b=self.c('C04',{'dim':2,'mod':3})
        p=A.distill(a,U);self.assertEqual(p,A.distill(b,U))
        z=A.certificate(b,p);self.assertTrue(A.verify(z))
        self.assertEqual(len(R.decode(z['candidate_rows'])),12)
        self.assertEqual((A.optimize(b,z)['lower'],A.optimize(b,z)['upper']),(4,4))
    def test_fiber_coverage_exact(self):
        a=self.c('cover_interval',{'N':5});p=A.distill(a,F)
        c=self.c('C11',{'length':3,'differ':1});z=A.certificate(c,p);self.assertTrue(A.verify(z))
        self.assertTrue(T.fast(A.C.relation(c.source,R.decode(z['projected'])))(c.parameters))
        r=A.optimize(c,z);self.assertEqual((r['lower'],r['upper']),(2,2));self.assertEqual(r['transport'],'complement')
    def test_empty_fiber(self):
        c=self.c('cover_empty',{'N':4});z=A.certificate(c,A.distill(c,F))
        self.assertEqual(R.decode(z['candidate_rows']),frozenset((frozenset(),)))
        self.assertEqual(A.optimize(c,z)['status'],'infeasible_checked')
    def test_wrong_quantifier_rejected(self):
        c=self.c('fiber_universal',{'N':5})
        with self.assertRaises(A.Unsupported):A.certificate(c,A.distill(c,F))
    def test_fiber_duality_and_alternation(self):
        c=self.c('fiber_universal',{'N':5})
        fam=('image_fiber','outer_domain',('collect_fiber','element_domain',('not_fiber_test','fiber_test')))
        expr=('forall_family',fam,('forall_element',('not_element_test','member')))
        z=A.certificate(c,A.distill(c,expr));self.assertTrue(A.verify(z))
        self.assertEqual(z['signature'],['forall','forall',False])
        self.assertTrue(T.fast(A.C.relation(c.source,R.decode(z['projected'])))(c.parameters))
    def test_generic_transport_direction_and_polarities(self):
        small=frozenset((1,));big=frozenset((1,2));a=frozenset((small,big));b=frozenset((small,));d=frozenset((big,))
        for outer,inner,other in [('forall','exists',b),('exists','forall',b),('exists','exists',d),('forall','forall',d)]:
            for X,Y in ((a,other),(other,a)):A.check_transport(X,Y,outer,inner)
            for polarity in (True,False):
                for S in (frozenset(),small,big,frozenset((2,))):
                    def val(F):
                        q=all if outer=='forall' else any;v=all if inner=='forall' else any
                        return q(v((x in S)==polarity for x in row) for row in F)
                    self.assertEqual(val(a),val(other))
        with self.assertRaises(A.Unsupported):A.check_transport(b,d,'exists','forall')
    def test_transport_empty_families(self):
        emp=frozenset();one=frozenset((frozenset(),))
        for outer,inner in product(('forall','exists'),repeat=2):
            A.check_transport(emp,emp,outer,inner)
        with self.assertRaises(A.Unsupported):A.check_transport(emp,one,'forall','exists')
    def test_cert_tamper(self):
        c=self.c('directed_gap',{'N':5});z=A.certificate(c,A.distill(c,U))
        for key in ('forward','backward','candidate_rows','projected'):
            bad=copy.deepcopy(z);bad[key]=R.encode(T.wrap(True))
            with self.assertRaises(ValueError):A.verify(bad)
    def test_program_forward_reference_invalid(self):
        c=self.c('directed_gap',{'N':5});p=A.distill(c,U)
        p=copy.deepcopy(p);code=list(R.decode(p['body']['code']));op,rs=code[0]
        code[0]=(op,(('step',999),));p['body']['code']=R.encode(tuple(code))
        from hashlib import sha256
        p['name']='composition_'+sha256(A.canonical(p['body']).encode()).hexdigest()[:20]
        with self.assertRaises(ValueError):A.execute(c,p)
    def test_dual_goal_signature(self):
        c=self.c('directed_gap',{'N':5})
        e=('not_goal',('exists_family',minimum(ROWS),('forall_element','member')))
        z=A.certificate(c,A.distill(c,e));self.assertEqual(z['signature'],['forall','exists',False])
    def test_budget_no_false_proof(self):
        c=self.c('cover_interval',{'N':4})
        s=A.search([c],max_cost=1,register_cap=4,trial_cap=4,agenda_cap=20)
        self.assertIsNone(s['selected']);self.assertTrue(s['reasons'])
    def test_tiny_open_search_can_find_fiber(self):
        c=self.c('cover_directed',{'N':3})
        s=A.search([c],max_cost=4,register_cap=300,trial_cap=1000,agenda_cap=4000)
        self.assertIsNotNone(s['selected'])
        self.assertTrue(A.verify(A.certificate(c,A.distill(c,R.decode(s['selected']['expr'])))))
    def test_out_of_scope_does_not_break_old_route(self):
        for n in self.f['unsupported']:
            s=Spec(str(path(n)))
            with self.assertRaises(A.Unsupported):A.context(s.term,s.params)
        # inherited local route still available
        s=Spec(str(path('C05')));sh=A.C.shape(s.term,{'size':3});self.assertTrue(A.C.local_check(A.C.local_certificate(sh)))
if __name__=='__main__':unittest.main()
