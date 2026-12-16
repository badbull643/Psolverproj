import time,unittest
from pathlib import Path
from psolve import repair_engine as N,capability_engine as C,mission_engine as E,base_objects as O,base_engine as B,construct_unified as K,growth as G
ROOT=Path(__file__).resolve().parents[1]
class Repair(unittest.TestCase):
    def check(self,cohort,i):
        d=E.read(ROOT/'cases'/cohort/(i+'.json'))
        r=N.solve(d,30000)
        self.assertTrue(r['verified'],r.get('reason'))
        self.assertEqual(sum(r['work'].values()),r['total_paid'])
        C.verify(d,r['certificate'],30000,time.monotonic()+5)
        a=O.Arena();w=a.unpack(r['certificate']);b=w.args[1]
        return d,r,a.value(b.args[1])
    def test_ordered_product_and_absolute_difference(self):
        for i in ('10','12'):
            d,r,c=self.check('new_design',i)
            self.assertTrue(r['repairs'][0]['stats']['checked_composition'])
            self.assertTrue(c['definitions'])
            self.assertEqual(c['kind'],'construction_v185')
            bad=dict(c,task_digest='foreign')
            with self.assertRaises(G.Invalid):K.verify(d,bad)
    def test_cut_split_and_obstruction(self):
        d,r,c=self.check('cut_regression','04')
        self.assertTrue(r['repairs'][0]['stats']['checked_composition'])
        d,r,c=self.check('cut_regression','21')
        self.assertEqual(c['kind'],'construction_obstruction_v185')
    def test_no_false_construction(self):
        from psolve import mission as M
        d=M.normalize(dict(schema=M.SCHEMA,kind='construct',inputs=[dict(type='int',values=[-2,0,3])],output='int',parameters={'z':0,'one':1},condition='result==x0+z and result==x0+one'))
        self.assertFalse(N.solve(d,30000)['verified'])
    def test_merge_ablated(self):
        d=E.read(ROOT/'cases/new_design/12.json')
        r=N.solve(d,30000,repair=False)
        self.assertFalse(r['repairs'][0]['stats'].get('checked_composition',0))
if __name__=='__main__':unittest.main()
