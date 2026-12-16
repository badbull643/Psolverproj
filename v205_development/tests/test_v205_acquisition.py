import collections,json,subprocess,sys,time,unittest,os,tempfile
from pathlib import Path
from psolve import base_objects as O,base_engine as B,mission_engine as E,base_ring as P,residual_unified as U,lean_engine as L,recursive_engine as R
ROOT=Path(__file__).resolve().parents[1]
class AcquiredTests(unittest.TestCase):
    def setUp(self):self.rows=E.read(ROOT/'acquired_capabilities_v205.json')
    def test_catalogue_from_induction(self):
        a=O.Arena()
        for row in self.rows:
            q=a.unpack(row['wire']);self.assertEqual(q.op,'definition/capability')
            self.assertEqual(q.args[0].atom,row['name']);self.assertTrue(row['name'].startswith('acquired-'))
            for n in a.rows.values():
                if n.op=='logic/literal':self.assertIs(type(n.args[0].atom),bool)
                if n.op=='goal/host':self.assertIn(n.args[0].atom,L.PRIMITIVES)
        x=E.read(ROOT/'diagnostics_v205/induction.json')
        self.assertTrue(all(len(q['origins'])>=2 for q in x['acquired']))
    def test_primitive_only_and_empty_cannot_solve(self):
        d=E.read(ROOT/'cases/v202_fresh/08.json')
        for mode in ('primitive-only','empty'):
            self.assertFalse(L.solve(d,self.rows,seconds=10,mode=mode)['verified'])
    def test_real_lean_import_and_replay(self):
        d=E.read(ROOT/'cases/v202_fresh/08.json')
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)/'out.json'
            cmd=[sys.executable,'-m','psolve.lean_engine',str(ROOT/'cases/v202_fresh/08.json'),'--library',str(ROOT/'acquired_capabilities_v205.json'),'--out',str(out)]
            env=dict(os.environ,PYTHONPATH=str(ROOT/'lean_source'),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
            subprocess.run(cmd,env=env,cwd=ROOT/'lean_source',check=True,timeout=20)
            r=E.read(out);self.assertTrue(r['verified']);self.assertEqual(r['answer'],6)
            v,_=R.verify(d,r['certificate'],300000,time.monotonic()+15);self.assertEqual(v,6)
        names={x.name for x in (ROOT/'lean_source/psolve').glob('*.py')}
        self.assertTrue(names.isdisjoint({'discovery_engine.py','strategy_engine.py','dispatch_engine.py','recursive_engine.py','capability_engine.py','real_symbolic.py','ordered_engine.py','support_engine.py','synthesis_engine.py','literal_eval.py'}))
    def test_generic_equality_check_rejects_false(self):
        e=L.Engine(300000,10,self.rows);a=e.a
        with self.assertRaises(U.Unsupported):e.solve(B.req(a,'equal',P.const(a,1),P.const(a,2),B.declare(a,())))
if __name__=='__main__':unittest.main()
