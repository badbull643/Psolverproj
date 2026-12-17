import json,unittest,sys
from pathlib import Path
from psolve import collection_discovery as D, universal_discovery as U, base_objects as O, scoped_proof as C,proof_rules as Q
from psolve.program_kernel import Invalid
PRIOR=Path(sys.argv.pop(1)) if len(sys.argv)>1 and not sys.argv[1].startswith('-') else Path('cp67_experiment/cp67.json')
def prior():
    x=json.loads(PRIOR.read_text());b=D.Book();b.rd=D.import_rd(x.get('training_book',x));return b
def miss(s):return dict(schema='psolver-v185',kind='evaluate',parameters={},term=s)
RAT='exists(x,integers(50,200),(13*x+43)/(7*x+21)==(8*x+828)/(7*x+21))'
FACTOR='exists(x,integers(50,200),(13*x+41)*(7*x+33)==(13*x+41)*(11*x-595))'
TRANSFER='exists(x,integers(50,200),(23*x+71)*(2*x+49)==(23*x+71)*(9*x-1064))'
DOUBLE='exists(x,integers(50,200),29/(13*x+47)==(17023/457)/(17*x+19))'
class Controls(unittest.TestCase):
    def test_collection_is_program_value(self):
        m=U.Meter(10000)
        fs=(U.Closure(1,D.app('add',D.arg(0),D.D.literal(2))),U.Closure(1,D.app('mul',D.arg(0),D.D.literal(3))))
        p=D.transformer(D.app('sub',D.arg(0),D.arg(1)))
        fn=D.execute(m,p,(fs,),{})
        self.assertEqual(D.invoke(m,fn,(7,),{}),-12)
        with self.assertRaises(Invalid):D.invoke(m,fn,(7,8),{})
    def test_discovery_and_rebind(self):
        b=prior();r=D.run(miss(FACTOR),b,400000,'dev-factor')
        self.assertEqual(r['status'],'certified');self.assertEqual(r['winner']['lane'],'collection');k=r['winner']['transformer']
        q=D.run(miss(TRANSFER),b,45000,'dev-rebind')
        self.assertEqual(q['status'],'certified');self.assertTrue(q['winner']['inherited']);self.assertEqual(q['winner']['transformer'],k)
        a=O.Arena(U.Meter(100000));t=a.unpack(q['task']);p=a.unpack(q['proof']);self.assertTrue(C.replay(a,a.m,t,p))
        with self.assertRaises(Invalid):C.replay(a,a.m,t,Q.proof(a,t.args[0],'truth',(),()))
    def test_recursive_collection_transform(self):
        b=prior();r=D.run(miss(RAT),b,400000,'dev-rat');self.assertEqual(r['status'],'certified');k=r['winner']['transformer']
        q=D.run(miss(DOUBLE),b,800000,'dev-double');self.assertEqual(q['status'],'certified')
        self.assertEqual(q['winner']['lane'],'collection')
        self.assertIn(k,b.defs[q['winner']['transformer']]['dependencies'])
    def test_negative_and_undefined(self):
        b=prior();D.run(miss(RAT),b,400000,'dev-rat')
        r=D.run(miss(RAT.replace('integers(50,200)','integers(0,1)')),b,45000,'false')
        self.assertNotEqual(r['status'],'certified')
        r=D.run(miss('exists(x,integers(0,100),x/0==5)'),b,10000,'undefined')
        self.assertNotEqual(r['status'],'certified')
    def test_budget_determinism(self):
        r=D.run(miss(RAT),prior(),30000,'same');q=D.run(miss(RAT),prior(),30000,'same')
        self.assertEqual(r,q);self.assertEqual(sum(r['ledger'].values()),r['paid'])
        self.assertEqual(D.run(miss(RAT),prior(),100,'tiny')['paid'],100)
if __name__=='__main__':unittest.main()
