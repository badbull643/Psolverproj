import copy,json,unittest
from psolve import composition as C,projection as P,terms as T,reasoning as R
from composition_experiment import FIXTURE,shape,path,read,independent_literal
from psolve.spec import Spec

# A reference construction of the selected recipe is only used for engineering
# controls. The experiment discovers independently in its frozen search space.
RCP=dict(select='false',map='image_all',reduce='minimal',outer='forall',inner='exists',membership='absent',negate=False)

class CompositionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.f=read(FIXTURE)
    def sh(self,n,p):return shape(dict(encoding=n,parameters=p),self.f)
    def test_bounded_search_discovers_not_supplied_target(self):
        tr=[shape(r,self.f) for r in self.f['train']];d=C.synthesize(tr)
        self.assertEqual(len(d['records']),576);self.assertEqual(d['recipe'],RCP)
        self.assertEqual(d['admitted'],10);self.assertTrue(T.fast(R.decode(d['witness']))({}))
        self.assertTrue(R.same(T.fast(R.decode(d['query']))({}),R.decode(d['score'])))
    def test_reconstruct_original_representation_and_steps(self):
        sh=self.sh('C04',{'dim':2,'mod':3});c=C.exact_profile(sh,RCP);p=C.verify_profile(c)
        self.assertEqual(p['witnessed_supports'],12);self.assertEqual(p['instantiation_steps'],36)
        old=P.projection(P.descriptor(sh.source,sh.parameters));g=R.decode(old['ground'])
        expected=frozenset(frozenset(v for i,v in enumerate(g) if e['mask']&(1<<i)) for e in old['conflicts'])
        self.assertEqual(C.positive_supports(sh,c),expected)
        self.assertTrue(C.eval_term(C.relation(sh.source,R.decode(c['terms'])[-1]),sh.parameters))
    def test_named_profile_term_roundtrip_and_no_extra_opcode(self):
        sh=self.sh('C01',{'size':3});c=C.exact_profile(sh,RCP);C.verify_profile(c)
        a,b,d,new=R.decode(c['terms'])
        self.assertEqual(C.eval_term(new,sh.parameters),6)
        self.assertFalse(any(u.op=='opaque' or 'projection' in u.op for t in (a,b,d,new) for u in T.walk(t)))
    def test_tampered_stages_rejected(self):
        sh=self.sh('C04',{'dim':2,'mod':3});c=C.exact_profile(sh,RCP)
        b=copy.deepcopy(c);A,B,D=R.decode(b['values']);b['values']=R.encode((A,B,frozenset(list(D)[1:])))
        with self.assertRaises(ValueError):C.verify_profile(b)
        b=copy.deepcopy(c);b['terms']=R.encode((T.wrap(True),)*4)
        with self.assertRaises(ValueError):C.verify_profile(b)
    def test_unverified_recipe_rejected_by_stage_obligation(self):
        sh=self.sh('directed_gap',{'N':5});r=dict(RCP,select='true');c=C.exact_profile(sh,r)
        with self.assertRaises(ValueError):C.verify_profile(c)
        r=dict(RCP,inner='forall');c=C.exact_profile(sh,r)
        with self.assertRaises(ValueError):C.verify_profile(c)
    def test_redundancy_and_dual_quantification(self):
        sh=self.sh('redundant',{'N':5})
        a=C.exact_profile(sh,RCP);p=C.verify_profile(a)
        self.assertGreater(p['mapped'],p['reduced'])
        b=C.exact_profile(sh,dict(RCP,outer='exists',inner='forall',membership='present',negate=True))
        self.assertEqual(C.positive_supports(sh,a),C.positive_supports(sh,b));C.verify_profile(b)
    def test_existing_count_backend_matches(self):
        sh=self.sh('C08',{'board':4,'queens':4});c=C.exact_profile(sh,RCP);C.verify_profile(c)
        b=C.backend(sh,C.positive_supports(sh,c))
        self.assertEqual((b['lower'],b['upper']),(2,2))
    def test_local_C05_C06_positive_and_literal(self):
        for n,expected,answer in [('C05',5,7),('C06',9,6)]:
            sh=self.sh(n,{'size':3});c=C.local_certificate(sh);p=C.local_check(c)
            self.assertEqual(p['unique_patterns'],expected)
            self.assertGreater(p['instantiation_steps'],0)
            self.assertTrue(C.eval_term(C.relation(sh.source,R.decode(c['terms'])[-1]),sh.parameters))
            b=C.backend(sh,C.positive_supports(sh,c));self.assertEqual((b['lower'],b['upper']),(answer,answer))
    def test_signed_constraints_not_monotone(self):
        sh=self.sh('signed',{'N':7,'K':3});c=C.local_certificate(sh);C.local_check(c)
        self.assertTrue(any(q for p,q in C.flat_patterns(c)))
        self.assertIsNone(C.positive_supports(sh,c));self.assertIsNone(C.backend(sh,None))
        self.assertEqual(C.eval_term(R.decode(c['terms'])[-1],sh.parameters),1)
        self.assertTrue(C.eval_term(C.relation(sh.source,R.decode(c['terms'])[-1]),sh.parameters))
    def test_ambient_quantifier_and_noncardinality_objective(self):
        sh=self.sh('ambient',{'N':6});c=C.local_certificate(sh);C.local_check(c)
        self.assertTrue(C.eval_term(C.relation(sh.source,R.decode(c['terms'])[-1]),sh.parameters))
        self.assertEqual(C.eval_term(R.decode(c['terms'])[-1],sh.parameters),3)
        sh=self.sh('weighted',{'N':7,'K':3});c=C.exact_profile(sh,RCP);C.verify_profile(c)
        self.assertEqual(C.eval_term(R.decode(c['terms'])[-1],sh.parameters),9)
        self.assertIsNone(C.backend(sh,C.positive_supports(sh,c)))
    def test_local_tamper(self):
        sh=self.sh('C05',{'size':3});c=C.local_certificate(sh)
        b=copy.deepcopy(c);b['groups']=R.encode(frozenset())
        with self.assertRaises(ValueError):C.local_check(b)
        b=copy.deepcopy(c);b['terms']=R.encode((T.wrap(True),T.wrap(True)))
        with self.assertRaises(ValueError):C.local_check(b)
    def test_scope_and_assignment_caps(self):
        for n in self.f['unsupported']:
            s=Spec(str(path(n)))
            with self.assertRaises(C.Unsupported):C.shape(s.term,s.params)
        s=self.sh('C06',{'size':3})
        with self.assertRaises(C.Unsupported):C.local_terms(s,10)
        with self.assertRaises(C.Unsupported):C.shape(s.source,s.parameters,10)
    def test_query_depending_on_inner_binder_abstains(self):
        s,a,b=map(T.var,('s','a','b'))
        # Force inner binder underneath a connective; not a leading range.
        t=T.maximum(s,T.subsets(T.integers(1,4)),T.card(s),T.forall(a,s,(a==1)|T.forall(b,T.integers(1,4),T.member(b,s))))
        with self.assertRaises(C.Unsupported):C.shape(t,{})
    def test_empty_ground_and_empty_conflict(self):
        s,a=map(T.var,('s','a'))
        t=T.maximum(s,T.subsets(T.integers(1,0)),T.card(s),T.forall(a,s,a==1));sh=C.shape(t,{})
        c=C.exact_profile(sh,RCP);C.verify_profile(c)
        r=C.backend(sh,C.positive_supports(sh,c));self.assertEqual((r['lower'],r['upper']),(0,0))
        t=T.count(s,T.subsets(T.integers(1,3)),T.forall(a,T.integers(1,3),T.wrap(False)))
        sh=C.shape(t,{});c=C.local_certificate(sh);C.local_check(c)
        self.assertEqual(C.positive_supports(sh,c),frozenset((frozenset(),)))
        self.assertIsNone(C.backend(sh,C.positive_supports(sh,c)))
        self.assertEqual(C.eval_term(R.decode(c['terms'])[-1],{}),0)
if __name__=='__main__':unittest.main()
