import copy,time,unittest
from fractions import Fraction as F
from psolve import base_engine as B,base_objects as O,base_ring as P,mission as M,residual_unified as U,program_kernel as K

def task(st):return M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters={},term=st))
class UniversalB(unittest.TestCase):
    def test_exact_objects(self):
        a=O.Arena();b=O.Arena()
        self.assertIsNot(a.atom(True),a.atom(1))
        self.assertIs(a.datum({2,3}),a.datum({3,2}))
        self.assertIsNot(a.datum((2,3)),a.datum((3,2)))
        x=a.call('x',a.atom(1));p=a.seq(x,x)
        self.assertIs(p.args[0],p.args[1])
        w=a.pack(p);q=b.unpack(w);self.assertIs(q.args[0],q.args[1])
        with self.assertRaises(K.Invalid):a.seq(q)
        w=copy.deepcopy(w);w['nodes'][-1][2][0]=w['root']
        with self.assertRaises(K.Invalid):b.unpack(w)
    def test_generic_name_and_subtask(self):
        e=B.Engine();a=e.a;x=P.var(a,'x');s=B.declare(a,{'x'})
        eq=B.req(a,'equal',P.expr(a,'add',x,x),P.expr(a,'mul',P.const(a,2),x),s)
        t=B.req(a,'name',a.call('claim',B.req(a,'subtask',eq),a.atom(True)))
        v,p=e.solve(t);self.assertEqual(v.op,'definition/checked')
        self.assertIs(B.Checker(a,e.m).check(t,p),v)
        wrong=B.req(a,'name',a.call('claim',eq,a.atom(False)))
        with self.assertRaises(U.Unsupported):e.solve(wrong)
        with self.assertRaises(K.Invalid):B.Checker(a,e.m).check(wrong,p)
    def test_sums_and_replay(self):
        for st,expected in [
            ('total(i,integers(-50,401),3*i**4+2*i**2+1,True)',sum(3*i**4+2*i**2+1 for i in range(-50,402))),
            ('total(i,integers(-3,4),total(j,integers(1,10),(i+j)**2,True),True)',sum((i+j)**2 for i in range(-3,5) for j in range(1,11))),
            ('total(i,integers(3,2),i**9,True)',0),
            ('total(i,integers(1,40),i**7/3,True)',F(sum(i**7 for i in range(1,41)),3))]:
            d=task(st);r=B.solve(d);self.assertTrue(r['verified'],r)
            v,_=B.verify(d,r['certificate'],300000,time.monotonic()+10)
            self.assertEqual(v,expected)
            w=copy.deepcopy(r['certificate']);w['root']-=1
            with self.assertRaises(K.Invalid):B.verify(d,w,300000,time.monotonic()+10)
    def test_learned_composition(self):
        e=B.Engine();d=task('total(i,integers(1,7),i**2,True)');e.solve(B.mission_task(e.a,d));lib=e.export_names()
        r=B.solve(task('total(j,integers(-11,41),4*j**2+3*j**5,True)'),library=lib)
        self.assertEqual(r['answer'],sum(4*j**2+3*j**5 for j in range(-11,42)))
        self.assertGreater(r['B_stats']['learned_invocation'],0)
        self.assertGreater(r['B_stats']['named'],0)
    def test_meter_and_false_name(self):
        r=B.solve(task('total(i,integers(1,10),i**2,True)'),cap=1)
        self.assertFalse(r['verified'])
        e=B.Engine();a=e.a;s=B.declare(a,{'x'});x=P.var(a,'x')
        with self.assertRaises(U.Unsupported):e.solve(B.name_task(a,x,x,'x',s))
        t=B.req(a,'equal',x,x,s);e.active.add(t)
        with self.assertRaises(K.Invalid):e.solve(t)
if __name__=='__main__':unittest.main()
