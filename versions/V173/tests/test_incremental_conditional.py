import copy,itertools,unittest
from psolve import (incremental_conditional as I,conditional_decomposition as X,bound_composition as B,
                    recursive_bounds as D,costed_bounds as C,evidence_allocation as E)
from v163_experiment import Runtime
from v168_experiment import names
from test_conditional_decomposition import fixture

def controller(cap=192000,**kw):
    ns=names();return I.Controller(Runtime(),ns['V166'],ns['V163'],D.Budget(max_local=128),C.Cost(cap),**kw)
class IncrementalTests(unittest.TestCase):
    def test_exact_brute(self):
        n,es=fixture();c=controller();cert=D.drain(c.optimize(tuple(range(n)),es,1000))
        optimum=max(m.bit_count() for m in range(1<<n) if not any(m&e==e for e in es))
        v=I.verify_any(n,es,cert);self.assertEqual((v['lower'],v['upper']),(optimum,optimum))
        self.assertLessEqual(c.paid(),c.cost.work_cap)
    def test_zero_tables_cheap_closure(self):
        # 1 separator plus two length-six paths: disjoint pack equals a
        # feasible independent set on each unselected branch.
        n=13;es=B.normalized(n,[3<<i for i in [1,2,3,4,5,7,8,9,10,11]]+[1|(1<<i) for i in (1,3,5,7,9,11)])
        c=controller();cert=D.drain(c.optimize(tuple(range(n)),es,1000))
        self.assertEqual(cert['kind'],'conditional_interval_v1')
        self.assertTrue(I.verify(n,es,cert)['exact']);self.assertEqual(c.incremental_trace['acquired'],0)
    def test_exact_table_refinement(self):
        n=13;es=B.normalized(n,[ (1<<i)|(1<<j) for vs in (range(1,7),range(7,13)) for i,j in itertools.combinations(vs,2) ]+[1|(1<<i) for i in range(1,13)])
        c=controller();cert=D.drain(c.optimize(tuple(range(n)),es,1000));v=I.verify_any(n,es,cert)
        self.assertEqual((v['lower'],v['upper']),(2,2));self.assertEqual(c.incremental_trace['acquired'],1)
        self.assertTrue(c.incremental_trace['steps']);q=copy.deepcopy(cert);next(iter(q['tables'].values()))['table'][-1]+=1
        with self.assertRaises(ValueError):I.verify(n,es,q)
    def test_partial_and_tamper(self):
        n,es=fixture();sep=(0,);blocks=(tuple(range(1,8)),tuple(range(8,15)))
        branches,patterns,bounds,_=I.prepare(n,es,sep,blocks,X.Meter(100000),'positional')
        cert=I.make_cert(n,es,sep,blocks,branches,bounds,{},{});v=I.verify(n,es,cert)
        optimum=max(m.bit_count() for m in range(1<<n) if not any(m&e==e for e in es))
        self.assertLessEqual(v['lower'],optimum);self.assertGreaterEqual(v['upper'],optimum)
        for mutate in (lambda q:q['branches'].pop(),lambda q:q['branches'][0].update(upper=99),
                       lambda q:q['branches'][0]['parts'][0].update(pack=[1,1]),
                       lambda q:q['witness'].update(mask=(1<<n)-1),
                       lambda q:q['blocks'][0].append(0)):
            q=copy.deepcopy(cert);mutate(q)
            with self.assertRaises(ValueError):I.verify(n,es,q)
    def test_dominance(self):
        branches=[dict(chosen=0,parts=[((0,),'a')]),dict(chosen=2,parts=[((0,),'b')])]
        bounds={'a':dict(lower=1,upper=2),'b':dict(lower=2,upper=3)}
        l,u,rows=I.intervals(branches,bounds)
        self.assertEqual((l,u),(3,4))
        g,_=I.offers(branches,bounds,rows,l);self.assertEqual(set(g),{'b'})
        g,_=I.offers(branches,bounds,rows,l,True);self.assertEqual(set(g),{'a','b'})
    def test_zero_cap(self):
        n,es=fixture();c=controller(0);cert=D.drain(c.optimize(tuple(range(n)),es,0))
        self.assertEqual(I.verify_any(n,es,cert)['upper'],n);self.assertEqual(c.paid(),0)
    def test_retained_partial_with_fallback(self):
        n=25;es=B.normalized(n,[(1<<i)|(1<<j) for vs in (range(1,13),range(13,25)) for i,j in itertools.combinations(vs,2)]+[1|(1<<i) for i in range(1,n)])
        c=controller(8000);cert=D.drain(c.optimize(tuple(range(n)),es,100))
        self.assertEqual(cert['kind'],'conditional_intersection_v1');v=I.verify_any(n,es,cert)
        self.assertLessEqual(v['lower'],2);self.assertGreaterEqual(v['upper'],2);self.assertEqual(c.incremental_trace['status'],'partial')
        self.assertLessEqual(c.paid(),8000)
    def test_intersection(self):
        n,es=fixture();sep=(0,);blocks=(tuple(range(1,8)),tuple(range(8,15)))
        branches,patterns,bounds,_=I.prepare(n,es,sep,blocks,X.Meter(100000),'gated')
        a=I.make_cert(n,es,sep,blocks,branches,bounds,{},{});c=controller(0)
        b=D.drain(c.optimize(tuple(range(n)),es,0));v=I.verify_any(n,es,dict(kind='conditional_intersection_v1',conditional=a,fallback=b))
        aa=I.verify(n,es,a);bb=E.verify(n,es,b);self.assertEqual((v['lower'],v['upper']),(max(aa['lower'],bb['lower']),min(aa['upper'],bb['upper'])))
    def test_gated_transport(self):
        n,es=fixture();sep=(0,);blocks=(tuple(range(1,8)),tuple(range(8,15)))
        # Permute local labels, exact independent verifier reconstructs.
        order=(0,6,2,3,4,5,1,7,10,9,8,12,11,14,13)
        es=X.relabel(n,es,order,X.Meter(100000))
        br,pa,bo,_=I.prepare(n,es,sep,blocks,X.Meter(100000),'gated')
        cert=I.make_cert(n,es,sep,blocks,br,bo,{},{});I.verify(n,es,cert)
if __name__=='__main__':unittest.main()
