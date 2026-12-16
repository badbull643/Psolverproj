import time,unittest
from pathlib import Path
from psolve import admission_engine as A,base_objects as O,mission_engine as E,mission as M,reasoning as R,residual_unified as U
ROOT=Path(__file__).resolve().parents[1]
def fixture(path):return E.read(ROOT/'cases'/path)
def options():
    return dict(catalogue=E.read(ROOT/'control/v187_templates.json'),legacy_library=E.read(ROOT/'control/v191_library.json'),library=E.read(ROOT/'control/v192_library.json'),strategies=E.read(ROOT/'v193_library.json'))
class Admission(unittest.TestCase):
    def test_scope_not_theorem(self):
        for f,ok in [('v188_breadth/16.json',True),('v195_fresh/13.json',False),('regression_exposed/S5.json',False),('regression_fresh/C3.json',False),('v191_fresh/06.json',False),('v195_fresh/14.json',False)]:
            d=M.normalize(fixture(f));m=U.Meter(100000,time.monotonic()+10)
            flag,why=A.admission(R.decode(d['term']),m);self.assertEqual(flag,ok,(f,why))
            self.assertLess(m.paid,200)
    def test_shared_transfer_and_ledger(self):
        d=fixture('v188_breadth/16.json')
        old=U.Meter
        r=A.solve(d,**options())
        self.assertIs(U.Meter,old)
        self.assertTrue(r['verified'],r.get('reason'));self.assertEqual(r['answer'],3725)
        self.assertEqual(sum(r['work'].values()),r['total_paid'])
        a=O.Arena();w=a.unpack(r['certificate'])
        self.assertEqual(w.args[1].op,'proof/refined-evaluate')
        self.assertEqual(w.args[1].args[1].args[1].op,'proof/fibre-evaluate')
        self.assertTrue(r['shared_agendas'][0]['stats'].get('B_resumed:B/transported-fibre'))
        self.assertEqual(A.verify(d,r['certificate'],300000,time.monotonic()+10)[0],3725)
    def test_preserve_old_route(self):
        d=fixture('regression_exposed/S5.json')
        r=A.solve(d,**options())
        self.assertTrue(r['verified'],r.get('reason'));self.assertEqual(r['answer'],48)
        self.assertFalse(r['admissions'][0]['admitted'])
        self.assertFalse(r['shared_agendas'])
        self.assertEqual(A.verify(d,r['certificate'],300000,time.monotonic()+10)[0],48)
    def test_shared_inherited_subtask(self):
        # The precise selected proof route is not prescribed. Check the
        # ordinary external result and ledger with a new finite domain.
        d=fixture('v193_fresh/15.json')
        r=A.solve(d,**options());self.assertTrue(r['verified'])
        self.assertEqual(r['answer'],12);self.assertTrue(r['shared_agendas'])
        self.assertEqual(A.verify(d,r['certificate'],300000,time.monotonic()+10)[0],12)
        self.assertEqual(sum(r['work'].values()),r['total_paid'])
if __name__=='__main__':unittest.main()
