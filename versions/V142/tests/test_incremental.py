import copy,json,unittest
from pathlib import Path
from types import MappingProxyType
from psolve import incremental as I,dispatch as D,fork as F,agenda as A,terms as T,reasoning as R,opportunity as U,reservation as V,decision as E
from efficiency_experiment import setup_eff
from reservation_experiment import extra
class IncrementalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _,cls.g,cls.l,cls.p=setup_eff()
    def test_cache_index_invalidation_and_clone_identity(self):
        from psolve.dispatch import Index,counters
        t=T.var('a')<=T.var('b');ix=Index(counters())
        with I.scope('cached') as s:
            ix.add(0,t);self.assertEqual(F.pure_mask(ix,t)[0],1)
            self.assertEqual(F.pure_mask(ix,t)[0],1);self.assertEqual(s.stats['rigid_mask_hits'],1)
            x=F.clone_index(ix,counters());x.add(1,t);self.assertEqual(F.pure_mask(x,t)[0],2)
            self.assertEqual(F.pure_mask(ix,t)[0],1)
            ix.add(1,t);self.assertEqual(F.pure_mask(ix,t)[0],2)
        with I.scope('cached') as s:
            F.pure_mask(ix,t);self.assertEqual(s.stats['rigid_mask_misses'],1)
    def test_readonly_bindings_and_resolve_sharing(self):
        t=T.var('x')<=T.var('y')
        with I.scope('shared'):
            self.assertIs(A.resolve(t,{}),t)
            st=A.State((A.Goal(t,2),),(None,),{})
            self.assertIsInstance(st.bindings,MappingProxyType)
            with self.assertRaises(TypeError):st.bindings[('hole',0,1)]=t
            self.assertTrue(R.same(A.resolve(t,st.bindings),t))
    def test_cache_bounded_and_run_local(self):
        with I.scope('cached') as s:
            for i in range(I.CAP+5):self.assertEqual(s.memo('x',i,lambda:i),i)
            self.assertEqual(len(s.cache),I.CAP);self.assertEqual(s.stats['evictions'],5)
        self.assertIsNone(I.current())
    def test_metadata_uses_exact_certificate_text(self):
        with I.scope('cached') as s:
            a=I.metadata('demo','A',lambda:1);b=I.metadata('demo','A',lambda:99);c=I.metadata('demo','B',lambda:2)
            self.assertEqual((a,b,c),(1,1,2))
    def test_exact_purchased_branch_and_archive(self):
        t=extra('delayed_guard','V139Unit')
        a=V.run(t,self.g,self.p['reserved_fixed'],self.l)
        for m in ('shared','cached','combined'):
            with I.scope(m) as s:b=V.run(t,self.g,self.p['reserved_fixed'],self.l)
            self.assertEqual(U.canonical(a),U.canonical(b))
            self.assertTrue(V.verify(t,self.g,self.p['reserved_fixed'],self.l,b,True))
            if m!='cached':self.assertGreater(s.stats['shared_states'],0)
            if m!='shared':self.assertGreater(s.stats['rigid_mask_hits'],0)
    def test_diagnostic_same_with_fallback_and_multiple_branches(self):
        t=extra('delayed_guard','V139Diagnostic')
        d=E.probe_descriptor(t,self.g,self.p['reserved_fixed']['base']['prior'],self.l)
        a=U.run(d)
        with I.scope('combined'):b=U.run(d)
        self.assertEqual(U.canonical(a),U.canonical(b))
        self.assertTrue(U.verify(b,True))
    def test_no_cached_acceptance_of_tampered_certificate(self):
        from psolve import definitions as D
        a=self.g.definitions[0]
        with I.scope('cached'):
            _=a.contract;_=a.procedure
            bad=copy.deepcopy(a.to_data());bad['certificate']['symbolic_trace']=['none']
            with self.assertRaises((ValueError,TypeError,KeyError)):D.GuardedDefinition.from_data(bad)
if __name__=='__main__':unittest.main()
