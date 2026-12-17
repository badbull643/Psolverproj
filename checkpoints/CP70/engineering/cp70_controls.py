import json,sys,unittest
from pathlib import Path
from psolve import hypersection_discovery as H,universal_discovery as U,base_objects as O,scoped_proof as C,proof_rules as Q
from psolve.program_kernel import Invalid
PRIOR=Path(sys.argv.pop(1)) if len(sys.argv)>1 and not sys.argv[1].startswith('-') else Path('cp69_experiment/cp69.json')
def get_prior():
    x=json.loads(PRIOR.read_text())
    if 'training_book' in x:
        p=x['training_book'];p['methods'].update(x['method_training_book']['methods']);return p
    return x
def m(s):return dict(schema='psolver-v185',kind='evaluate',parameters={},term=s)
LINEAR='exists(x,integers(0,100),exists(y,integers(0,100),(x+y==53) and (2*x+3*y==142)))'
CROSS='exists(x,integers(11,35),exists(y,integers(11,35),(x+y*y==378) and (2*x+y*y==395) and (x*y==323)))'
CROSS2='exists(x,integers(11,35),exists(y,integers(11,35),(x+y*y==418) and (2*x+y*y==436) and (x*y==360)))'
RING='exists(w,integers(11,35),exists(x,integers(11,35),exists(y,integers(11,35),exists(z,integers(11,35),(w+x==36) and (x+y==40) and (y+z==44) and (w+2*z==60)))))'
class Controls(unittest.TestCase):
    def test_coupled_witness_and_transfer(self):
        b=H.Book(get_prior());r=H.run(m(LINEAR),b,120000,'dev-two')
        self.assertEqual(r['status'],'certified');self.assertEqual(r['winner']['values'],[['int',17],['int',36]])
        self.assertEqual(len([q for q in r['winner']['chain'] if q['kind']=='section']),2)
        p=H.run(m('exists(x,integers(0,100),exists(y,integers(0,100),(x+y==58) and (2*x+3*y==156)))'),b,120000,'dev-transfer')
        self.assertEqual(p['status'],'certified');self.assertGreater(p['winner']['inherited_sections'],0)
        a=O.Arena(U.Meter(100000));task=a.unpack(p['task']);cert=a.unpack(p['proof']);self.assertTrue(C.replay(a,a.m,task,cert))
        with self.assertRaises(Invalid):C.replay(a,a.m,task,Q.proof(a,task.args[0],'truth',(),()))
    def test_joint_projection_and_transfer(self):
        b=H.Book(get_prior());r=H.run(m(CROSS),b,1500000,'dev-cross')
        self.assertEqual(r['status'],'certified');self.assertGreater(r['new_crosses'],0)
        self.assertTrue(any(q['kind']=='cross' for q in r['winner']['chain']))
        q=H.run(m(CROSS2),b,160000,'dev-cross-transfer')
        self.assertEqual(q['status'],'certified');self.assertGreater(q['winner']['inherited_crosses'],0)
        self.assertEqual(q['winner']['values'],[['int',18],['int',20]])
    def test_four_variables_sparse(self):
        b=H.Book(get_prior());r=H.run(m(RING),b,500000,'dev-ring')
        self.assertEqual(r['status'],'certified');self.assertEqual(len(r['winner']['values']),4)
        self.assertEqual(sum(q['kind']=='section' for q in r['winner']['chain']),4)
    def test_no_coupling(self):
        r=H.run(m(LINEAR),H.Book(get_prior()),120000,'dev-no-coupled',coupled=False)
        self.assertNotEqual(r['status'],'certified')
    def test_negative_and_deterministic_budget(self):
        a=m(LINEAR.replace('integers(0,100)','integers(0,5)'))
        r=H.run(a,H.Book(get_prior()),30000,'negative');s=H.run(a,H.Book(get_prior()),30000,'negative')
        self.assertEqual(r,s);self.assertNotEqual(r['status'],'certified');self.assertEqual(r['paid'],sum(r['ledger'].values()))
        self.assertEqual(H.run(m(LINEAR),H.Book(get_prior()),100)['paid'],100)
if __name__=='__main__':unittest.main()
