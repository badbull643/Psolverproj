import time,unittest,collections
from pathlib import Path
from psolve import base_objects as O,capability_learning as L,learning_engine as V,capability_engine as C,residual_unified as U,mission_engine as E
ROOT=Path(__file__).resolve().parents[1]
def library():
    m=U.Meter(10000000,time.monotonic()+20);a=O.Arena(m);groups=collections.defaultdict(list)
    for p in sorted((ROOT/'development_sources').glob('*_answer.json')):
        r=E.read(p);d=E.read(str(p).replace('_answer.json','_input.json'));C.verify(d,r['certificate'],300000,time.monotonic()+10)
        w=a.unpack(r['certificate'])
        for root,inside in L.cuts(w,m):
            if not list(L.visible_contracts(root,inside,m)) or not L.boundary(root,inside,m):continue
            groups[L.shape(root,inside,m)].append((root,inside))
    rows=[]
    for g in groups.values():
        if len(g)<2:continue
        s=L.Generalizer(a,m,[i for _,i in g[:2]]).scheme([r for r,_ in g[:2]])
        for r,i in g:assert any(w is r for w in L.apply(a,s,r.args[0],L.boundary(r,i,m),m))
        wire=a.pack(s);rows.append(dict(name=L.name(wire),scheme=wire))
    return rows
class Learning(unittest.TestCase):
    def test_ablation_and_transfer(self):
        lib=library();self.assertEqual(len(lib),2)
        e=V.Engine(learned=());self.assertFalse(e.contracts);self.assertFalse(e.schemes)
        d=E.read(ROOT/'cases/v188_breadth/16.json')
        opts=dict(catalogue=E.read(ROOT/'control/v187_templates.json'),legacy_library=E.read(ROOT/'control/v191_library.json'),library=E.read(ROOT/'control/v192_library.json'),strategies=E.read(ROOT/'v193_library.json'))
        empty=V.solve(d,learned=(),**opts);self.assertFalse(empty['verified'])
        r=V.solve(d,learned=lib,**opts);self.assertTrue(r['verified'],r.get('reason'));self.assertEqual(r['answer'],3725)
        self.assertTrue(r['learned_hits']);self.assertEqual(sum(r['work'].values()),r['total_paid'])
        self.assertEqual(C.verify(d,r['certificate'],300000,time.monotonic()+10)[0],3725)
    def test_type_and_name_rejection(self):
        m=U.Meter(10000,time.monotonic()+5);a=O.Arena(m)
        p=a.call('learn/hole',a.symbol('integer'),a.atom(0))
        self.assertIsNone(L.matches(p,a.atom(True),{},m))
        self.assertIsNone(L.matches(p,p,{},m))
        with self.assertRaises(L.Invalid):V.Engine(learned=[dict(name='foreign',scheme=library()[0]['scheme'])])
    def test_empty_selection(self):
        selected,stats=L.select_portfolio([],[])
        self.assertEqual(selected,[]);self.assertEqual(stats['covered'],0)
if __name__=='__main__':unittest.main()
