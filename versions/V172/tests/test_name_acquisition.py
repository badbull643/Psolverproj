import copy,unittest
from psolve import name_acquisition as N,reasoning as R,symbolic_control as M,budget_naming as B
from acquisition_experiment import frozen,ctx,library,registry
def outcome(rank,spent,setup=32,stop='policy_pause'):
    return dict(rank=rank,spent=spent,setup_rows=setup,stop=stop)
P=[['primitive'],['primitive','terminal'],['primitive','intermediate','hierarchical']]
F=('fiber','forall','exists',True,2)+(0,)*len(N.SYNTAX_OPS)
class AcquisitionTests(unittest.TestCase):
    def test_purchase_charge_and_exact_witness(self):
        profile=[dict(feature=F,outcomes=[outcome(0,500),outcome(0,300,64),outcome(0,400,96)])]
        d=N.purchase(F,profile,P,'coarse',0);self.assertEqual(d['selected'],1)
        self.assertTrue(N.verify_purchase(d,profile,P))
        self.assertEqual(N.purchase(F,profile,P,'coarse',256)['selected'],0)
        forged=dict(d,selected=0)
        with self.assertRaises(ValueError):N.verify_purchase(forged,profile,P)
    def test_quality_preferred_to_fee_and_censored_penalty(self):
        p=[dict(feature=F,outcomes=[outcome(1,200),outcome(0,1000),outcome(0,10,stop='prefix_censored')])]
        self.assertEqual(N.purchase(F,p,P,'coarse',999)['selected'],1)
    def test_unseen_signature_keeps_primitive(self):
        p=[dict(feature=F,outcomes=[outcome(0,10),outcome(0,5),outcome(1,1)])]
        feat=('fiber','exists','exists',True)+F[4:]
        d=N.purchase(feat,p,P,'syntax',0);self.assertEqual(d['reason'],'unseen_signature_fallback')
        self.assertEqual(d['selected'],2);self.assertEqual(P[d['selected']][0],'primitive')
    def test_symbolic_neighbor_distance(self):
        fa=F[:4]+(3,)+F[5:]
        p=[dict(feature=F,outcomes=[outcome(0,10),outcome(1,5),outcome(1,2)]),
           dict(feature=fa,outcomes=[outcome(1,10),outcome(0,5),outcome(1,2)])]
        d=N.purchase(fa,p,P,'arity',0);self.assertEqual(d['neighbors'],[1]);self.assertEqual(d['selected'],1)
        self.assertTrue(N.verify_purchase(d,p,P))
    def test_reject_portfolio_without_primitive(self):
        with self.assertRaises(ValueError):N.purchase(F,[],[['terminal']],'coarse',0)
    def test_cohort_features_no_parameter_leak(self):
        f=frozen();a=ctx(dict(encoding='cover_cycle',parameters={'N':5}),f);b=ctx(dict(encoding='cover_cycle',parameters={'N':6}),f)
        self.assertEqual(N.features([a]),N.features([b]))
        c=ctx(dict(encoding='cover_interval',parameters={'N':5}),f)
        mixed=N.features([a,c]);self.assertEqual(mixed[:4],F[:4]);self.assertIn(-1,mixed[4:])
    def test_terminal_only_is_real_subalphabet(self):
        lib=library();r=registry('terminal',lib);both=registry('flat_always',lib)
        self.assertEqual(len(r.names),1);self.assertGreater(len(both.names),len(r.names))
        self.assertTrue(all(n in both.names and both.names[n]==v for n,v in r.names.items()))
    def test_simulation_charges_only_opened_lanes_and_censors(self):
        step=dict(consumed=128,spent=128,available=True,queue=0,gain=0,best=None)
        z=N.simulate({'primitive':[step],'terminal':[step]},['primitive','terminal'],dict(patience=8,fairness=1,min_trials=512),128,512,96)
        self.assertEqual(z['spent'],256);self.assertEqual(z['setup_rows'],192);self.assertEqual(z['stop'],'prefix_censored')
    def test_rank_null_and_quality(self):
        r=N.rank_outcomes([dict(score=None),dict(score=(2,2,4)),dict(score=(2,3,2))])
        self.assertEqual([x['rank'] for x in r],[3,0,1])
    def test_leave_group_out_calibration_replay(self):
        rs=[dict(feature=F,outcomes=[outcome(0,100),outcome(0,150),outcome(0,200)]),
            dict(feature=F,outcomes=[outcome(0,200),outcome(0,250),outcome(0,300)])]
        z=N.calibrate(rs,P,['coarse','arity'],[0,128])
        self.assertEqual(z['mode'],'coarse');self.assertEqual(z['fee'],0)
        self.assertEqual(z['candidates'][z['selected']]['spent'],300)
if __name__=='__main__':unittest.main()
