import itertools,json,random,time,unittest
from pathlib import Path
from psolve import compact as Q,base_objects as O,base_engine as B,residual_unified as U,cross_checker as C,lean_engine as L
ROOT=Path(__file__).resolve().parents[1]
ROWS=json.loads((ROOT/'combined_v207.json').read_text())
OLD=json.loads((ROOT/'acquired_v206.json').read_text())
def d(s):return dict(schema='psolver-v185',kind='evaluate',parameters={},term=s)
def arena(s):
    m=U.Meter(300000,time.monotonic()+10);a=O.Arena(m);return m,a,B.mission_task(a,d(s))
class Acquired(unittest.TestCase):
    def solve(self,s,v):
        r=L.solve(d(s),ROWS)
        self.assertTrue(r['verified'],r.get('reason'));self.assertEqual(r['answer'],v)
        m,a,t=arena(s);w=a.unpack(r['certificate']);self.assertEqual(a.value(C.Checker(a,m).check(t,w)),v)
        return r
    def test_chain_and_ablation(self):
        s='count(q,sequences(integers(0,1),22),forall(i,integers(0,20),q[i]+q[i+1]!=2))'
        r=self.solve(s,46368)
        self.assertTrue(any(q['proof']=='proof/compact-network' for q in r['learned_events']))
        self.assertFalse(L.solve(d(s),OLD)['verified'])
    def test_random_coupled_products(self):
        rng=random.Random(2072)
        for _ in range(16):
            n=rng.randrange(3,7);k=rng.randrange(1,4);mod=rng.randrange(2,4)
            s=f'total(q,sequences(integers(0,{k}),{n}),total(i,integers(0,{n-1}),q[i]**2,True),forall(i,integers(0,{n-2}),(q[i]+q[i+1])%{mod}!=0))'
            v=sum(sum(x*x for x in q) for q in itertools.product(range(k+1),repeat=n) if all((x+y)%mod!=0 for x,y in zip(q,q[1:])))
            self.solve(s,v)
    def test_connected_components(self):
        m,a,t=arena('count(q,sequences(integers(0,1),4),q[0]!=q[1] and q[2]!=q[3])')
        cs=Q.partition(a,t,m);self.assertEqual([a.value(q.args[1]) for q in cs.args],[(0,1),(2,3)])
    def test_functions(self):
        self.solve('count(q,functions(integers(5,8),integers(1,3)),forall(i,integers(5,7),q[i]!=q[i+1]))',24)
    def test_colourings(self):
        self.solve('count(q,colourings(integers(2,5),3),forall(i,integers(2,4),q[i]!=q[i+1]))',24)
    def test_quantifiers(self):
        self.solve('exists(q,sequences(integers(0,1),20),q[0]==2)',False)
        self.solve('forall(q,sequences(integers(0,1),20),q[0]<=1)',True)
    def test_polynomial_congruence(self):
        self.solve('total(q,tuples(integers(-20,10000),integers(-100,100)),q[0]**2+q[1]**2,q[0]%5==1 and q[1]**2<=100 and q[1]%2==0)',
            sum(x*x+y*y for x in range(-20,10001) for y in range(-10,11) if x%5==1 and y%2==0))
    def test_forged_component(self):
        s='count(q,sequences(integers(0,1),4),q[0]!=q[1] and q[2]!=q[3])';r=L.solve(d(s),ROWS)
        m,a,t=arena(s);w=a.unpack(r['certificate']);self.assertEqual(w.args[1].op,'proof/compact-product')
        p,=w.args[1].args
        with self.assertRaises(B.Invalid):C.Checker(a,m).check(t,B.proof(a,t,'compact-product',a.seq(*reversed(p.args))))
    def test_forged_order(self):
        m,a,t=arena('count(q,sequences(integers(0,1),4),q[0]!=q[1])')
        c=Q.partition(a,t,m).args[0]
        ts=Q.table_tasks(a,c,m);vs=a.seq(*(Q.table(a,k,m) for k in ts.args));ct=Q.contract_task(a,c,vs,m)
        with self.assertRaises(U.Unsupported):C.Checker(a,m).check(ct,B.proof(a,ct,'compact-contract',a.datum((0,0))))
    def test_partial_rejected(self):
        m,a,t=arena('count(q,sequences(integers(0,1),4),q[0]%q[1]==1)')
        with self.assertRaises(U.Unsupported):Q.partition(a,t,m)
    def test_empty_domain(self):
        self.solve('total(q,tuples(integers(4,2),integers(1,10)),q[0]+q[1],True)',0)
if __name__=='__main__':unittest.main()
