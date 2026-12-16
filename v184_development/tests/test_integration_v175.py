import unittest,tempfile,json
from pathlib import Path
from psolve import integration as V, projection as P, reasoning as R, terms as T
from psolve.spec import Spec
from psolve import incremental_conditional as I, bound_composition as B
class Integration(unittest.TestCase):
    def make(self,body,params=None):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        p=Path(d.name)/'input.py'
        p.write_text('PARAMS='+repr(params or {})+'\nq,u,v=map(var,("q","u","v"))\n'+''.join(f'{k}=param({k!r})\n' for k in (params or {}))+'PROBLEM='+body+'\n')
        return str(p)
    def test_literal_admission(self):
        p=self.make('maximum(q,subsets(integers(0,n)),card(q),forall(u,q,forall(v,q,(u==v)|(abs(u-v)!=1))))',{'n':8})
        s=Spec(p);self.assertTrue(V.cheap_admission(s));z=V.native_attempt(p)
        self.assertEqual(z['status'],'checked');self.assertEqual((z['verified']['lower'],z['verified']['upper']),(5,5))
        self.assertTrue(z['literal_witness_checked']);P.check_projection(z['projection'])
        es=B.normalized(len(R.decode(z['projection']['ground'])),[r['mask'] for r in z['projection']['conflicts']])
        cert=json.loads(json.dumps(z['certificate']));self.assertTrue(I.verify_any(9,es,cert)['exact'])
        # Wrong projection descriptor must not replay.
        z['projection']['descriptor']['parameters']['n']=7
        with self.assertRaises(ValueError):P.check_projection(z['projection'])
    def test_bounded_power(self):
        p=self.make('maximum(q,subsets(integers(0,n)),card(q),forall(u,q,forall(v,q,(u==v)|((u-v)**e>=4))))',{'n':8,'e':2})
        z=V.native_attempt(p);self.assertEqual(z['status'],'checked');self.assertEqual(z['verified']['lower'],5)
        for e in [-1,5]:
            s=Spec(self.make('maximum(q,subsets(integers(0,n)),card(q),forall(u,q,forall(v,q,(u==v)|((u-v)**e>=4))))',{'n':8,'e':e}))
            with self.assertRaises(P.Unsupported):P.inspect(P.descriptor(s.term,s.params))
    def test_nonliteral_power_rejected(self):
        s=Spec(self.make('maximum(q,subsets(integers(0,3)),card(q),forall(u,q,forall(v,q,u**v!=4)))'))
        with self.assertRaises(P.Unsupported):P.inspect(P.descriptor(s.term,s.params))
    def test_unsupported_fallback(self):
        p=self.make('count(u,integers(1,5),u%2==0)')
        self.assertFalse(V.cheap_admission(Spec(p)))
        self.assertEqual(V.native_attempt(p)['status'],'not_admitted')
        r,_=V.solve(p,1,None,0,lambda *a:({'answer':2,'strength':'exhaustive','how':'enumerated'},'ANSWER: 2'))
        self.assertEqual(r['evidence_status'],'legacy_exact_claim');self.assertEqual(r['answer'],2)
    def test_native_short_circuit(self):
        p=self.make('maximum(q,subsets(integers(0,6)),card(q),forall(u,q,forall(v,q,(u==v)|(abs(u-v)!=1))))')
        def fail(*a):self.fail('called legacy after checked exact')
        r,_=V.solve(p,3,None,0,fail);self.assertEqual(r['evidence_status'],'certified_exact')
        self.assertEqual(r['answer'],4);self.assertEqual(r['legacy_allocated_seconds'],0.0)
    def test_evidence_no_upgrade(self):
        for st,how in [('search','local search'),('pattern','mesh agrees'),('exact-structure','checked on samples'),('partial','best so far')]:
            r=V.arbitrate(dict(answer=7,strength=st,how=how),dict(status='not_admitted'))
            self.assertIsNone(r['answer']);self.assertEqual(r['candidate'],7)
        r=V.arbitrate(dict(answer=99,strength='exhaustive'),dict(status='checked',verified=dict(lower=3,upper=5,exact=False)))
        self.assertEqual(r['interval'],[3,5]);self.assertEqual(r['candidate'],3);self.assertIsNone(r['answer']);self.assertIn('evidence_conflict',r)
        r=V.arbitrate(dict(answer=4,strength='exhaustive'),dict(status='checked',verified=dict(lower=3,upper=5,exact=False)))
        self.assertIsNone(r['answer']);self.assertEqual(r['legacy_claim']['value'],4)
    def test_budget_skip(self):
        self.assertEqual(V.bounded_native('/invalid',0)['status'],'not_attempted')
    def test_rejected_noncardinal(self):
        p=self.make('maximum(q,subsets(integers(1,4)),card(q)*2)')
        self.assertFalse(V.cheap_admission(Spec(p)))
if __name__=='__main__':unittest.main()
