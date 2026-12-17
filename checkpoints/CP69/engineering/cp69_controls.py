import json,sys,unittest
from pathlib import Path
from fractions import Fraction
from psolve import adaptive_collection as A,collection_discovery as CD,relational_discovery as D,universal_discovery as U
from psolve import base_objects as O,scoped_proof as C,proof_rules as Q
from psolve.program_kernel import Invalid
PRIOR=Path(sys.argv.pop(1)) if len(sys.argv)>1 and not sys.argv[1].startswith('-') else Path('cp68_experiment/cp68.json')
def b():
    p=json.loads(PRIOR.read_text());return A.import_book(p.get('training_book',p))
def cold():
    z=b();z.rd.defs={k:d for k,d in z.rd.defs.items() if d['kind']!='method'};z.rd.stats.clear();z.methods={};z.utility.clear();z.lane_wins.clear();return z
def mission(s):return dict(schema='psolver-v185',kind='evaluate',parameters={},term=s)
class Controls(unittest.TestCase):
    def test_vector_memo(self):
        m=U.Meter(100000);v=A.VectorMemo(m)
        rows=((2,4,3),(7,5,2),(4,3,9))
        p=D.app('div',D.app('sub',D.arg(0),D.arg(1)),D.arg(2))
        expected=tuple(CD.scalar_eval(m,p,r,{},{}) for r in rows)
        self.assertEqual(v.eval(p,tuple(zip(*rows)),{},{}),expected)
        before=m.paid;self.assertEqual(v.eval(p,tuple(zip(*rows)),{},{}),expected);self.assertEqual(m.paid-before,1)
        for _ in range(2):
            with self.assertRaises(Invalid):v.op('div',(1,2),(0,1))
    def test_method_no_inherited_method_and_transfer(self):
        z=cold();self.assertFalse(z.method_names(U.Meter(10000)))
        r=A.run(mission('exists(x,integers(50,200),x+43==200)'),z,100000,'dev-shift',collection_only=True)
        self.assertEqual(r['status'],'certified');k=r['winner']['method'];self.assertIn(k,z.methods)
        self.assertGreater(r['new_methods'],0)
        r=A.run(mission('exists(x,integers(50,200),314/x==2)'),z,100000,'dev-reciprocal',collection_only=True)
        self.assertEqual(r['status'],'certified');k=r['winner']['method'];self.assertIn(k,z.methods)
        self.assertEqual(z.methods[k]['program'],('invoke',('arg',0),('arg',1)))
        t=A.run(mission('exists(x,integers(50,200),623/x==7)'),z,12000,'dev-transfer',collection_only=True)
        self.assertEqual(t['status'],'certified');self.assertTrue(t['winner']['method_inherited']);self.assertEqual(t['winner']['method'],k)
        no=A.import_book(z.snapshot());no.methods={};no.utility.clear()
        t0=A.run(mission('exists(x,integers(50,200),623/x==7)'),no,12000,'dev-removed',collection_only=True,synthesis=False)
        self.assertNotEqual(t0['status'],'certified')
        a=O.Arena(U.Meter(100000));task=a.unpack(t['task']);proof=a.unpack(t['proof']);self.assertTrue(C.replay(a,a.m,task,proof))
        with self.assertRaises(Invalid):C.replay(a,a.m,task,Q.proof(a,task.args[0],'truth',(),()))
    def test_budget_determinism(self):
        q=mission('exists(x,integers(50,200),314/x==2)')
        r=A.run(q,cold(),30000,'repeat',collection_only=True);s=A.run(q,cold(),30000,'repeat',collection_only=True)
        self.assertEqual(r,s);self.assertEqual(r['paid'],sum(r['ledger'].values()))
        self.assertEqual(A.run(q,cold(),100,'small',collection_only=True)['paid'],100)
    def test_negative(self):
        r=A.run(mission('exists(x,integers(0,1),314/x==2)'),cold(),100000,collection_only=True)
        self.assertNotEqual(r['status'],'certified')
    def test_paid_utility(self):
        z=cold();r=A.run(mission('exists(x,integers(50,200),x+43==200)'),z,100000,collection_only=True)
        self.assertEqual(r['status'],'certified');self.assertEqual(z.utility[r['winner']['method'],'proof'],1)
        self.assertEqual(z.lane_wins['collection'],1)
if __name__=='__main__':unittest.main()
