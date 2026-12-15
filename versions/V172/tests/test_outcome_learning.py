import copy,unittest
from psolve import outcome_learning as O,preference_learning as L,task_population as Q
from v164_experiment import Runtime,run_arm,input_case,inherited_name,PROTOCOL

class OutcomeTests(unittest.TestCase):
    def test_weighted_regret_uses_outcomes(self):
        def lab(a,b,w,l):return dict(winner=a,loser=b,winner_outcome=w,loser_outcome=l,gap_loss=l[0]-w[0],work_loss=l[1]-w[1] if l[0]==w[0] else 0)
        a,b=(0,2,3,4),(1,9,3,4)
        # Opposite labels from outcomes; no exact simultaneous preference fit.
        # Gap failure dominates a huge equal-gap work preference.
        labels=[lab(a,b,(0,900),(1,1)),lab(b,a,(1,1),(1,9999))]
        rt=Runtime();x=O.learn(rt,labels);p=O.validate_labels(labels)
        self.assertEqual(x['status'],'finite_empirical_optimum');self.assertEqual(x['candidates'],6400)
        self.assertEqual(O.loss(L.read_name(x['name'])[2],p),(0,9998,1))
        self.assertEqual(rt.pop.records[x['task']].status,'done')
    def test_no_observations_no_name(self):self.assertIsNone(O.learn(Runtime(),[])['name'])
    def test_tied_outcomes_and_foreign_boundary(self):
        f=dict(index=0,signature='a',rows=[[0,1,1,2],[1,2,2,2]],context={},prefix_paid=10,prefix_choices=[],chosen=0)
        a=dict(verified={'lower':2,'upper':3},paid=20)
        b=dict(a,intervened=dict(f,chosen=1));labs,ties=O.labels(f,a,[b]);self.assertFalse(labs);self.assertEqual(len(ties),1)
        c=copy.deepcopy(b);c['intervened']['signature']='other'
        with self.assertRaises(ValueError):O.labels(f,a,[c])
    def test_actual_intervention_replays_state(self):
        data=input_case('grid6');name=inherited_name();base,_=run_arm('unit_grid6',data,name,capture=1)
        self.assertTrue(base['checkpoints']);f=base['checkpoints'][0]
        i=next(r[0] for r in f['rows'] if r[0]!=f['chosen']);alt,_=run_arm('unit_grid6',data,name,intervention=dict(f,forced=i))
        self.assertEqual(alt['intervened']['signature'],f['signature']);self.assertEqual(alt['intervened']['chosen'],i)
        labs,ties=O.labels(f,base,[alt]);self.assertEqual(len(labs)+len(ties),1)
        bad=dict(f,forced=i,signature='forged')
        with self.assertRaises(ValueError):run_arm('unit_grid6',data,name,intervention=bad)
    def test_labels_do_not_accept_false_weights(self):
        with self.assertRaises(ValueError):O.validate_labels([dict(winner=[0,1,1,1],loser=[1,1,1,1],winner_outcome=[0,5],loser_outcome=[1,1],gap_loss=0,work_loss=0)])
if __name__=='__main__':unittest.main()
