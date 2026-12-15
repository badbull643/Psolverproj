"""V117 exposed development tests, no held-out or competition answers."""
import copy, itertools, json, unittest
from psolve import terms as T, reasoning as R, obligations as O, termops as TO, boundproof as B

def nested(n=4,k=3):
    s,a,b=map(T.var,('S','a','b'))
    d=T.subsets(T.integers(1,None),k)
    body=T.member(n,s)&T.forall(a,s,(a>=1)&T.forall(b,s,b*b%a==0))
    return d,body

def derived(n=4,k=3):
    s,a,b,c=map(T.var,('S','a','b','c'))
    d=T.subsets(T.integers(1,None),k)
    body=T.forall(a,s,T.member(n,s)) & T.forall(b,s,T.forall(c,s,c*c%b==0))
    return d,body

def solve(d,b,env=None,**kw):
    o=O.UpperBoundObligation.create('S',d,b)
    return o,O.ProofSpace(o,**kw).solve(env or {})

class Search(unittest.TestCase):
    def test_nested(self):
        d,b=nested()
        o,r=solve(d,b)
        self.assertEqual(r.status,'proved_bound')
        self.assertEqual(r.certificate.limit,16)
        self.assertTrue(r.certificate.verify(o,{}))
        ops=[s.operation for s in r.certificate.program.steps]
        self.assertIn('conjunct',ops)
        self.assertGreaterEqual(ops.count('instantiate_one'),2)
        self.assertTrue(TO.SetReduction('S',d,b).decide({}))

    def test_membership_discovered(self):
        d,b=derived()
        o,r=solve(d,b)
        self.assertEqual(r.certificate.limit,16)
        self.assertTrue(r.certificate.verify(o,{}))
        self.assertTrue(TO.SetReduction('S',d,b).decide({}))
        facts=O.replay(o,r.certificate.program.steps)
        self.assertTrue(any(R.same(t,T.member(4,T.var('S'))) for t in facts))

    def test_named_and_multiple_bounds(self):
        x,s=map(T.var,('x','S'))
        d=T.subsets(T.integers(1,None),2)
        b=T.named('constraint',T.forall(x,s,(x<=20)&(x<=7)))
        o,r=solve(d,b)
        self.assertEqual(r.certificate.limit,7)
        self.assertGreaterEqual(r.candidates,2)
        self.assertTrue(any(st.operation=='unname' for st in r.certificate.program.steps))

    def test_no_implied_disjunction(self):
        x,s=map(T.var,('x','S'))
        d=T.subsets(T.integers(1,None),2)
        for b in [T.forall(x,s,(x<=3)|(x>3)),T.forall(x,s,0%x==0)]:
            o,r=solve(d,b)
            self.assertEqual(r.status,'open_in_grammar')
            self.assertIsNone(r.certificate)

    def test_separate_domains(self):
        a,b,s=map(T.var,('a','b','S'))
        d=T.subsets(T.integers(1,None),2)
        cond=T.forall(a,s,T.forall(b,T.wrap(frozenset()),a<=b))
        o,r=solve(d,cond)
        self.assertIsNone(r.certificate)

    def test_budget_is_not_impossibility(self):
        a,s=map(T.var,('a','S'))
        d=T.subsets(T.integers(1,None),2)
        o,r=solve(d,T.forall(a,s,T.member(a+1,s)),max_facts=12)
        self.assertEqual(r.status,'budget_exhausted')
        self.assertIsNone(r.certificate)

    def test_dynamic_environment_and_tampering(self):
        n=T.param('n'); d,b=nested(n)
        o=O.UpperBoundObligation.create('S',d,b)
        p=O.ProofSpace(o)
        r=p.solve({'n':5})
        self.assertEqual(r.certificate.limit,25)
        self.assertEqual(p.solve({'n':0}).status,'open_in_grammar')
        data=json.loads(json.dumps(r.certificate.to_data()))
        self.assertTrue(O.BoundCertificate.from_data(data).verify(o,{'n':5}))
        self.assertFalse(O.BoundCertificate.from_data(data).verify(o,{'n':6}))
        bad=copy.deepcopy(data); bad['limit']=24
        self.assertFalse(O.BoundCertificate.from_data(bad).verify(o,{'n':5}))
        bad=copy.deepcopy(data)
        step=next(t for t in bad['program']['steps'] if t['operation']=='instantiate_one')
        step['premises'][-1]=0
        self.assertFalse(O.BoundCertificate.from_data(bad).verify(o,{'n':5}))
        bad=copy.deepcopy(data); bad['program']['steps'][-1]['operation']='substitute'
        self.assertFalse(O.BoundCertificate.from_data(bad).verify(o,{'n':5}))

    def test_necessary_information_audit(self):
        d,b=derived()
        o,r=solve(d,b)
        audit=O.necessity_audit(o,{})
        self.assertEqual(audit['status'],'audited')
        rows={x['ingredient'].get('rule',x['ingredient'].get('display')):x for x in audit['ablations']}
        self.assertEqual(rows['instantiate_one']['classification'],'necessary_in_grammar')
        self.assertEqual(rows['conjunct']['classification'],'necessary_in_grammar')
        self.assertEqual(rows['unname']['classification'],'not_necessary_in_grammar')
        self.assertEqual(rows['member(4, S)']['classification'],'necessary_in_grammar')
        alternate=rows['unname']['result']['certificate']
        self.assertTrue(O.BoundCertificate.from_data(alternate).verify(o,{}))

    def test_arithmetic_certificate_tampering(self):
        from unittest.mock import patch
        d,b=nested()
        o,r=solve(d,b)
        data=r.certificate.to_data()
        # Checker is not merely re-running the previous bound generator.
        with patch('psolve.unbsearch.Bounder.limit',side_effect=AssertionError('must not call generator')):
            self.assertTrue(r.certificate.verify(o,{}))
        bad=copy.deepcopy(data); bad['arithmetic']['coefficients']=R.encode(((0,),(0,1)))
        self.assertFalse(O.BoundCertificate.from_data(bad).verify(o,{}))
        bad=copy.deepcopy(data); bad['arithmetic']['rule']='affine_comparison'
        self.assertFalse(O.BoundCertificate.from_data(bad).verify(o,{}))

    def test_polynomial_dominance_witnesses(self):
        x=T.var('x')
        count=0
        for a,b,c in itertools.product(range(-3,4),range(-3,4),range(1,5)):
            t=(a*x+b)%(x*x+c)==0
            for w in B.witnesses(t,'x',{}):
                self.assertTrue(w.verify(t,'x',{}))
                self.assertTrue(all(not T.evaluate(t,{'x':n}) for n in range(max(1,w.limit+1),max(1,w.limit+1)+20)))
                count+=1
        self.assertGreater(count,100)

    def test_no_namespace_collision(self):
        x,s=map(T.var,('x','S'))
        d=T.subsets(T.integers(1,None),2)
        with self.assertRaises(ValueError):
            O.UpperBoundObligation.create('S',d,T.forall(x,s,x<=T.param('x')))

class Differential(unittest.TestCase):
    def test_nested_and_derived_finite_oracles(self):
        for factory,k,n in itertools.product((nested,derived),range(1,4),range(1,6)):
            d,b=factory(n,k)
            # All valid sets are contained in divisors of n^2, due to n in S.
            candidates=[v for v in range(1,n*n+1) if n*n%v==0]
            expected=any(T.evaluate(b,{'S':frozenset(t)}) for t in itertools.combinations(candidates,k))
            r=TO.SetReduction('S',d,b).decide({})
            self.assertEqual(r,expected,(factory.__name__,k,n))

    def test_countermodel(self):
        d,b=nested()
        o,r=solve(d,b)
        status,m=O.countermodel(o,{},3,16)
        self.assertEqual(status,'countermodel_found')
        self.assertTrue(m.verify(o,{}))
        self.assertTrue(O.Countermodel.from_data(json.loads(json.dumps(m.to_data()))).verify(o,{}))
        self.assertFalse(O.Countermodel(o,(),3,frozenset((1,2,3)),3).verify())
        self.assertEqual(O.countermodel(o,{},16,16)[0],'not_found_in_region')
        self.assertEqual(O.countermodel(o,{},16,10000,max_sets=10)[0],'budget_exhausted')

if __name__=='__main__': unittest.main()
