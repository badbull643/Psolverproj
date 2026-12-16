import time,unittest
from psolve import capability_engine as C,base_engine as B,base_objects as O,mission as M,residual_unified as U
def problem(src,**p):
    return M.normalize(dict(schema=M.SCHEMA,kind='evaluate',term=src,parameters=p))
class Capabilities(unittest.TestCase):
    def test_partial_binding_and_occurs(self):
        a=O.Arena();m=U.Meter(100000,time.monotonic()+5)
        c=C.contract(a);_,out,p=c.args
        d=problem('count(x,integers(L,H),x*x<=K)',L=-7,H=7,K=12)
        t=B.mission_task(a,d);b=C.unify(out,t,{},m)
        self.assertIsNotNone(b)
        partial=C.instantiate(a,p,b)
        self.assertTrue(C.is_hole(partial.args[1]))
        self.assertIsNone(C.unify(partial,B.req(a,'fibre',t,a.atom(True)),b,m))
        # Construct a cyclic binding candidate using an evaluation-shaped
        # object. Sort alone does not allow a self-containing substitution.
        self.assertIsNone(C.unify(out,B.req(a,'evaluate',out,a.datum({})),{},m))
        offers=list(C.offers(a,t,m,c))
        self.assertEqual(len(offers),1)
        self.assertIs(offers[0][0].args[2],B.req(a,'fibre',t,a.atom(0)))
    def test_exact_and_tamper(self):
        d=problem('count(x,integers(L,H),x*x<=K)',L=-700,H=700,K=205)
        r=C.solve(d);self.assertTrue(r['verified'],r);self.assertEqual(r['answer'],29)
        v,_=C.verify(d,r['certificate'],300000,time.monotonic()+5);self.assertEqual(v,29)
        # Independent B proof with foreign slot and foreign output.
        a=O.Arena();t=B.mission_task(a,d);c=C.contract(a)
        need=B.req(a,'fibre',t,a.atom(999))
        w=B.proof(a,t,'fibre-evaluate',a.call('offer',c,t,need),B.proof(a,need,'fibre'))
        with self.assertRaises(B.Invalid):C.verify(d,a.pack(w),300000,time.monotonic()+5)
        other=B.mission_task(a,problem('count(x,integers(L,H),x*x<=K)',L=-700,H=700,K=206))
        w=B.proof(a,t,'fibre-evaluate',a.call('offer',c,other,need),B.proof(a,need,'fibre'))
        with self.assertRaises(B.Invalid):C.verify(d,a.pack(w),300000,time.monotonic()+5)
    def test_exposed_transfer(self):
        from pathlib import Path
        from psolve import mission_engine as E
        d=E.read(Path(__file__).resolve().parents[1]/'cases/v188_breadth/16.json')
        r=C.solve(d);self.assertTrue(r['verified'],r);self.assertEqual(r['answer'],3725)
        a=O.Arena();w=a.unpack(r['certificate']);self.assertEqual(w.args[1].op,'proof/refined-evaluate')
        self.assertEqual(w.args[1].args[1].args[1].op,'proof/fibre-evaluate')
        self.assertTrue(r['portfolios'][0]['stats']['resumed'])
        self.assertEqual(C.verify(d,r['certificate'],300000,time.monotonic()+10)[0],3725)
if __name__=='__main__':unittest.main()
