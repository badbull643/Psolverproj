import unittest,copy
from psolve import task_population as Q,task_capabilities as K,terms as T,reasoning as R
from v146_experiment import frozen,runtime,emit_population,add_process,read,ROOT

class TaskPopulationTests(unittest.TestCase):
    def setUp(self):self.f=frozen();self.p=runtime(self.f)
    def test_portable_descriptor_and_symbolic_fields(self):
        d=Q.descriptor('term',T.param('n')+1,{'n':3},locks=('X',))
        i=self.p.submit(d);self.assertEqual(self.p.submit(d),i);self.assertEqual(len(self.p.records),1)
        self.assertEqual(R.decode(R.encode(d)),d)
        q=T.var('task');expr=T.image(q,T.wrap(self.p.snapshot()),q[Q.DESC][Q.GOAL])
        self.assertEqual(T.fast(expr)({}),frozenset((d[Q.GOAL],)))
        self.assertEqual(self.p.advance(1),'transition_cutoff');self.assertEqual(self.p.records[i].public,4)
    def test_dependencies_and_composition(self):
        a=self.p.submit(Q.descriptor('term',T.wrap(7)))
        b=self.p.submit(Q.descriptor('term',T.param('x')*2,options={'input_names':('x',)},deps=(a,)))
        self.assertEqual([r[Q.ID] for r in self.p.ready()], [a])
        self.p.advance(1);self.assertEqual([r[Q.ID] for r in self.p.ready()], [b])
        self.p.advance(2);self.assertEqual(self.p.records[b].public,14)
    def test_identity_includes_environment_and_claims(self):
        t=T.param('n');ds=[Q.descriptor('term',t,{'n':n},locks=(r,)) for n,r in [(1,'a'),(2,'a'),(1,'b')]]
        self.assertEqual(len(set(self.p.submit_many(ds))),3)
    def test_no_future_dependencies_and_atomic_admission(self):
        good=Q.descriptor('term',T.wrap(1));bad=Q.descriptor('term',T.wrap(2),deps=('unknown',))
        with self.assertRaises(ValueError):self.p.submit_many((good,bad))
        self.assertFalse(self.p.records)
        with self.assertRaises(ValueError):self.p.submit(Q.descriptor('unregistered',T.wrap(True)))
    def test_emission_is_symbolic_and_depth_checked(self):
        e,ids=emit_population(self.p,{'claims':[[0],[1],[0,1]]})
        self.assertEqual(len(ids),3);self.assertEqual(len(self.p.ready()),3)
        self.assertTrue(all(self.p.records[i].spec[Q.DEPTH]==1 for i in ids))
        self.p.advance(self.p.max_steps);self.assertTrue(all(self.p.records[i].status=='done' for i in ids))
        bad=Q.descriptor('term',T.wrap(1),depth=0)
        em=self.p.submit(Q.descriptor('term',T.wrap((bad,)),options={'emit':True},depth=0))
        self.p.advance(self.p.max_steps);self.assertEqual(self.p.records[em].status,'failed')
        self.assertNotIn(Q.digest(bad),self.p.records)
    def test_bad_emission_and_dependency_failure(self):
        bad=self.p.submit(Q.descriptor('term',T.wrap(1),options={'emit':True}))
        child=self.p.submit(Q.descriptor('term',T.wrap(2),deps=(bad,)))
        self.p.advance(self.p.max_steps)
        self.assertEqual(self.p.records[bad].status,'failed');self.assertEqual(self.p.records[child].status,'pending');self.assertFalse(self.p.ready())
    def test_caps_and_no_opaque(self):
        with self.assertRaises(ValueError):self.p.submit(Q.descriptor('term',T.wrap(1),depth=3))
        with self.assertRaises(TypeError):Q.descriptor('term',T.opaque(lambda:1))
        self.p.max_objects=1
        self.p.submit(Q.descriptor('term',T.wrap(1)))
        with self.assertRaises(ValueError):self.p.submit(Q.descriptor('term',T.wrap(2)))
        self.p.advance(1)
        with self.assertRaises(ValueError):self.p.advance(0)
    def test_meta_batch_is_bound_to_snapshot(self):
        _,ids=emit_population(self.p,{'claims':[[0],[0],[1]]})
        rows=self.p.ready(ids);q=Q.batch_problem(rows);mid=add_process(self.p,q,{},self.f,depth=1,meta=True)
        self.p.advance(self.p.max_steps,scope=mid);self.assertEqual(self.p.records[mid[2]].result['solve']['lower'],2)
        with self.assertRaises(ValueError):self.p.apply_batch(rows,mid[1])
        selected=self.p.apply_batch(rows,mid[2]);self.assertEqual(len(selected),2)
        with self.assertRaises(ValueError):self.p.apply_batch(rows,mid[2])
    def test_failed_or_foreign_result_not_a_schedule(self):
        _,ids=emit_population(self.p,{'claims':[[0],[0],[1]]})
        rows=self.p.ready(ids);q=Q.batch_problem(rows);mid=add_process(self.p,q,{},self.f,depth=1,meta=True)
        self.p.advance(self.p.max_steps,scope=mid)
        cert=self.p.records[mid[2]].result['certificate'];old=cert['signature'];cert['signature']=['forall','forall',False]
        with self.assertRaises(ValueError):self.p.apply_batch(rows,mid[2])
        cert['signature']=old
        self.assertEqual(len(self.p.ready(ids)),3)

if __name__=='__main__':unittest.main()
