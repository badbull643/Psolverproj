import copy,time,unittest
from psolve import budget_naming as B,compose_agenda as A,reasoning as R
from test_compose_agenda import U,F,ROWS,FIBER
from compose_agenda_experiment import ctx,read,FIXTURE
def clean(s):return {k:v for k,v in s.items() if k!='elapsed_ns'}
class BudgetNamingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.f=read(FIXTURE)
    def c(self,n,p):return ctx(dict(encoding=n,parameters=p),self.f)
    def library(self):
        c=self.c('directed_gap',{'N':5});d=self.c('cover_interval',{'N':4})
        return B.mine([('u',U,c.root_types),('f',F,d.root_types)])
    def test_mine_typed_shared_boundary(self):
        fs=self.library()
        self.assertEqual(len(fs),2)
        x=fs[0]['fragment'];self.assertEqual(x['body']['inputs'],['family','comparison'])
        self.assertEqual(x['body']['output'],'family');self.assertEqual(x['body']['actions'],3)
        reg=B.Registry([v['fragment'] for v in fs])
        c=self.c('directed_gap',{'N':5})
        named=('forall_family',(x['name'],ROWS,'smaller'),('exists_element',('not_element_test','member')))
        self.assertEqual(reg.expand(named),U);self.assertEqual(reg.program(c,named),A.distill(c,U))
        self.assertEqual(len(A.op_cost(named)),8)
        self.assertTrue(A.verify(A.certificate(c,reg.program(c,named))))
        wrong=('forall_family',(x['name'],'rows','smaller'),('exists_element','member'))
        with self.assertRaises(ValueError):reg.program(c,wrong)
    def test_single_program_no_support(self):
        c=self.c('directed_gap',{'N':5})
        self.assertEqual(B.mine([('u',U,c.root_types),('u',U,c.root_types)]),[])
    def test_fragment_tamper_and_invalid_ref(self):
        f=copy.deepcopy(self.library()[0]['fragment']);f['body']['actions']+=1
        with self.assertRaises(ValueError):B.Registry([f])
        f['name']=B._hash(f['body'])
        with self.assertRaises(ValueError):B.Registry([f])
        f=copy.deepcopy(self.library()[0]['fragment']);f['body']['template']=R.encode(('arg',99));f['name']=B._hash(f['body'])
        with self.assertRaises(ValueError):B.Registry([f])
    def test_resumed_and_fresh_identical(self):
        c=self.c('cover_directed',{'N':4})
        a=B.Agenda([c],max_cost=7);b=B.Agenda([c],max_cost=7)
        s=a.advance(7,5);self.assertEqual(s['reason'],'trial_cutoff');self.assertIsNone(s['selected'])
        self.assertEqual(a.advance(7,1000,deadline_ns=time.monotonic_ns()-1)['reason'],'wall_cutoff')
        a.advance(3,1000);a.advance(5,1000)
        self.assertEqual(clean(a.advance(7,1000)),clean(b.advance(7,1000)))
        self.assertEqual(a.valid,b.valid)
    def test_old_search_same_primitive_candidates(self):
        c=self.c('cover_directed',{'N':4})
        old=A.search([c],max_cost=7);a=B.Agenda([c],max_cost=7)
        s=a.advance(7,12000)
        self.assertEqual(s['trials'],old['trials']);self.assertEqual(s['accepted'],old['expanded'])
        self.assertEqual([dict(expr=v['expanded'],rows=v['rows'],elements=v['elements'],cost=v['primitive_cost'],transportable=v['transportable']) for v in a.valid],old['valid'])
    def test_cache_exact_context_and_return_copy(self):
        a=self.c('cover_interval',{'N':4});b=self.c('cover_interval',{'N':5})
        program=A.distill(a,F);cache=B.CheckedStore()
        z=cache.prepare(a,program);z['candidate_rows']=None
        self.assertTrue(A.verify(cache.prepare(a,program)))
        self.assertEqual((cache.hits,cache.misses,cache.verifications),(1,1,1))
        self.assertTrue(A.verify(cache.prepare(b,program)))
        self.assertEqual((cache.hits,cache.misses,cache.verifications),(1,2,2))
        bad=copy.deepcopy(program);bad['name']='forged'
        with self.assertRaises(ValueError):cache.prepare(a,bad)
        self.assertEqual(cache.verifications,2)
        self.assertEqual(cache.optimize(a,program),A.optimize(a,A.certificate(a,program)))
    def test_wrong_quantifier_still_rejected_after_naming(self):
        reg=B.Registry([v['fragment'] for v in self.library()])
        c=self.c('fiber_universal',{'N':5})
        name=next(n for n,(_,out,_) in reg.names.items() if out=='goal')
        expr=(name,FIBER,'smaller','member')
        with self.assertRaises(A.Unsupported):A.certificate(c,reg.program(c,expr))
if __name__=='__main__':unittest.main()
