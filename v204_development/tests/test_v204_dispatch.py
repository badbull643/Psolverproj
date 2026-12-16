import time,unittest
from fractions import Fraction as F
from psolve import dispatch_engine as D,b_dispatch as V,base_engine as B,base_objects as O,base_ring as P,square_objects as X,mission_engine as E,residual_unified as U
class DispatchTests(unittest.TestCase):
    def engine(self,mode='declarative',rows=None,**kw):
        return D.Engine(300000,15,capabilities=E.read('capabilities_v204.json') if rows is None else rows,mode=mode,**kw)
    def term(self,e):
        a=e.a;s=X.scoped(a,2);x,y=X.variables(a,s)
        return P.render(a,{(x,x,x,x):F(1),(x,x,x,y):F(-4),(x,x,y,y):F(6),(x,y,y,y):F(-4),(y,y,y,y):F(1),(x,x):F(2),(y,y):F(3)}),s
    def prove(self,e):
        a=e.a;p,s=self.term(e);t=X.square_task(a,p,s);v,w=e.solve(t)
        self.assertIs(v,a.atom(True));self.assertEqual(e.recursive_stats['square_steps'],3)
        ar=O.Arena();wire=a.pack(w);pr=ar.unpack(wire);m=U.Meter(300000,time.monotonic()+10)
        self.assertIs(D.Checker(ar,m).check(pr.args[0],pr),ar.atom(True))
        self.assertTrue(e.dispatch_stats['request']);self.assertTrue(any(z.op=='search/dependency' for z in e.dispatch.samples))
        return wire
    def test_actual_recursive_proofs(self):self.prove(self.engine())
    def test_reordered_dependencies(self):self.prove(self.engine('permuted'))
    def test_deleted_composition(self):
        e=self.engine('no-composition');p,s=self.term(e)
        with self.assertRaises(U.Unsupported):e.solve(X.square_task(e.a,p,s))
    def test_mined_only(self):
        e=self.engine('mined-only',square_library=E.read('square_library.json'));self.prove(e)
        self.assertEqual(e.recursive_stats['square_steps'],len(e.square_hits));self.assertFalse(e.dispatch_stats['accepted:compose-square'])
    def test_arbitrary_new_composition_without_engine_change(self):
        # A new two-hop name construction, not just a renamed existing
        # clause: request a delegated obligation, destructure its checked
        # proof, and bind the inner proof into the existing name checker.
        rows=[r for r in E.read('capabilities_v204.json') if r['name']!='name']
        rows.append(dict(name='unseen-name-via-delegation',head=['task/name',['claim','$child','$expected']],
          premises=[['request',['task/subtask','$child'],'$expected',['proof',['task/subtask','$child'],['proof/subtask','$pr']]]],
          result=['proof','$task',['proof/name','$pr']]))
        e=self.engine(rows=rows);a=e.a;s=X.scoped(a,1);p=P.const(a,3)
        child=B.req(a,'equal',p,p,s);t=B.req(a,'name',a.call('claim',child,a.atom(True)))
        v,w=e.solve(t);self.assertEqual(v.op,'definition/checked');self.assertEqual(e.dispatch_stats['accepted:unseen-name-via-delegation'],1)
        self.assertEqual(e.dispatch_stats['accepted:delegate'],1)
        self.assertEqual(e.dispatch_stats['accepted:ring-equality'],1)
    def test_bad_proof_template_rejected(self):
        rows=[dict(name='false',head=['task/equal','$l','$r','$s'],premises=[],result=['proof','$task',['proof/equal-ring']])]
        e=self.engine(rows=rows);a=e.a
        with self.assertRaises(U.Unsupported):e.solve(B.req(a,'equal',P.const(a,1),P.const(a,2),X.scoped(a,1)))
    def test_cyclic_request_rejected(self):
        rows=[dict(name='cycle',head=['task/subtask','$inner'],premises=[['request','$task','$v','$w']],result='$w')]
        e=self.engine(rows=rows);a=e.a
        with self.assertRaises(U.Unsupported):e.solve(B.req(a,'subtask',a.atom(1)))
    def test_undeclared_host_rejected(self):
        rows=[dict(name='bad',head=['task/subtask','$inner'],premises=[['host','__getattribute__',['$task'],'$w']],result='$w')]
        e=self.engine(rows=rows);a=e.a
        with self.assertRaises(U.Unsupported):e.solve(B.req(a,'subtask',a.atom(1)))
if __name__=='__main__':unittest.main()
