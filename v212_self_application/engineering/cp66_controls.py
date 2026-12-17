import unittest,copy
from psolve import universal_discovery as U,base_objects as O,scoped_proof as C,proof_rules as Q
from psolve.program_kernel import Invalid

def mission(s):return dict(schema='psolver-v185',kind='evaluate',parameters={},term=s)
def solve(s,b=None,cap=100000):
    return U.run(mission(s),b if b is not None else U.Book(),cap,s)
class Controls(unittest.TestCase):
    def test_core_proofs_and_refusals(self):
        r=solve('exists(x,integers(0,100),(((x+7)*5)+4)==189)')
        self.assertEqual(r['status'],'certified')
        m=U.Meter(100000);a=O.Arena(m);t=a.unpack(r['task']);p=a.unpack(r['proof'])
        self.assertTrue(C.replay(a,m,t,p))
        with self.assertRaises(Invalid):C.replay(a,m,t,Q.proof(a,t.args[0],'truth',(),()))
        self.assertNotEqual(solve('exists(x,integers(0,3),x+7==18)',cap=10000)['status'],'certified')
        self.assertNotEqual(solve('exists(x,integers(0,100),x/0==2)',cap=10000)['status'],'certified')
    def test_composition_and_rebinding(self):
        b=U.Book()
        s='exists(x,integers(0,100),((x+7)*5)+4==189)'
        a=solve(s,b)
        self.assertEqual(a['status'],'certified')
        self.assertTrue(any(len(d['shape'])>1 and d['dependencies'] for d in b.defs.values()))
        before=set(b.defs)
        r=solve('exists(x,integers(0,100),((x+9)*8)+11==355)',b)
        self.assertEqual(r['status'],'certified')
        self.assertTrue(any(e['kind']=='checked_segment' and e['program'] in before and e['end']-e['start']>1 for e in r['events']))
        self.assertTrue(any(d['dependencies'] for d in b.defs.values()))
    def test_nested_named_generation(self):
        b=U.Book()
        for s in ['exists(x,integers(0,100),(x+7)*5==185)',
                  'exists(x,integers(0,100),((x+8)*3)-4==104)']:
            self.assertEqual(solve(s,b)['status'],'certified')
        self.assertTrue(any(any(len(b.defs[k]['shape'])>1 for k in d['dependencies']) for d in b.defs.values()))
    def test_higher_order_program_value(self):
        m=U.Meter(10000);f=U.Closure(1,U.app('add',U.arg(0),U.arg(0)))
        g=U.Closure(1,U.app('mul',U.arg(0),U.arg(0)))
        compose=('invoke',('compose',U.arg(0),U.arg(1)),U.arg(2))
        self.assertEqual(U.run_program(m,compose,(f,g,3),{}),18)
        with self.assertRaises(Invalid):U.run_program(m,('invoke',U.arg(0),U.arg(1)),(3,4),{})
        with self.assertRaises(Invalid):U.run_program(m,('named','unknown'),(),{})
    def test_budget_and_determinism(self):
        s='exists(x,integers(0,100),((x+7)*5)+4==189)'
        self.assertEqual(solve(s),solve(s))
        r=solve(s,cap=100)
        self.assertEqual(r['status'],'bounded');self.assertEqual(sum(r['ledger'].values()),100)
    def test_deep_composition(self):
        s='x';n=13
        for _ in range(n):s='('+s+'+3)'
        r=solve('exists(x,integers(0,100),'+s+'==76)',cap=120000)
        self.assertEqual(r['status'],'certified')
        self.assertGreaterEqual(r['partial_edges'],n)
if __name__=='__main__':unittest.main()
