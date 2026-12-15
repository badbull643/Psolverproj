import copy,itertools,unittest,random
from psolve import (conditional_decomposition as X,bound_composition as B,evidence_allocation as E,
                    recursive_bounds as D,costed_bounds as C,proof_obligations as O)
from v163_experiment import Runtime
from v168_experiment import names

def fixture():
    n=15
    es=[(1<<i)|(1<<(i+1)) for r in (range(1,7),range(8,14)) for i in r]
    es += [1|(1<<i) for i in (1,3,5,8,10,12)]
    es += [(1<<0)|(1<<2)|(1<<4),(1<<0)|(1<<9)|(1<<11)]
    return n,B.normalized(n,es)
def controller(cap=192000,canonicalize=True):
    ns=names()
    return X.Controller(Runtime(),ns['V166'],ns['V163'],D.Budget(max_local=128),C.Cost(cap),canonicalize=canonicalize)
class ConditionalTests(unittest.TestCase):
    def test_exact(self):
        n,es=fixture();c=controller();cert=D.drain(c.optimize(tuple(range(n)),es,1000))
        self.assertEqual(cert['kind'],'conditional_exact_v1')
        opt=max(m.bit_count() for m in range(1<<n) if not any(m&e==e for e in es))
        self.assertEqual(X.verify(n,es,cert)['upper'],opt)
        self.assertEqual(c.conditional_trace['status'],'closed');self.assertLessEqual(c.paid(),c.cost.work_cap)
    def test_tamper(self):
        n,es=fixture();cert=D.drain(controller().optimize(tuple(range(n)),es,1000))
        for mutate in (lambda q:q['branches'].pop(),lambda q:q['branches'][0]['parts'][0]['order'].reverse(),lambda q:q['branches'][0].update(upper=99),lambda q:q['witness'].update(mask=0),lambda q:q['blocks'][0].append(q['separator'][0]),lambda q:next(iter(q['tables'].values()))['table'].__setitem__(0,99)):
            q=copy.deepcopy(cert);mutate(q)
            with self.assertRaises(ValueError):X.verify(n,es,q)
    def test_canonical_transport(self):
        n=7;es=B.normalized(n,(3,6,12,24,48,96,65,21,42))
        a,o,_=X.canonical(n,es,X.Meter(100000))
        order=(5,1,6,0,3,4,2);b=X.relabel(n,es,order,X.Meter(100000))
        c,p,_=X.canonical(n,b,X.Meter(100000))
        self.assertEqual(a,c);self.assertEqual(X.relabel(n,b,p,X.Meter(100000)),c)
    def test_canonical_cap_sound(self):
        n=12;es=()
        a,o,mode=X.canonical(n,es,X.Meter(100000))
        self.assertEqual(mode,'permutation_cap');self.assertEqual(o,tuple(range(n)));self.assertEqual(a,es)
    def test_budget_fallback(self):
        n,es=fixture();c=controller(0);cert=D.drain(c.optimize(tuple(range(n)),es,0))
        self.assertEqual(c.conditional_trace['reason'],'planning_cap')
        self.assertEqual(X.verify_any(n,es,cert)['upper'],n);self.assertEqual(c.paid(),0)
    def test_infeasible_assignment(self):
        n=14;es=B.normalized(n,(3,5,10,12,1<<0,1<<1,*(3<<i for i in range(2,13))))
        forbidden,residual=X.condition(es,3,3);self.assertIn(forbidden,es)
        forbidden,residual=X.condition(es,3,0);self.assertIsNone(forbidden)
        self.assertTrue(all(not e&3 for e in residual))
    def test_crossing_rejected(self):
        n,es=fixture();cert=D.drain(controller().optimize(tuple(range(n)),es,1000))
        new=B.normalized(n,es+(1<<1|1<<8,));cert['binding']=D.binding(n,new)
        with self.assertRaisesRegex(ValueError,'crossing'):X.verify(n,new,cert)
if __name__=='__main__':unittest.main()
