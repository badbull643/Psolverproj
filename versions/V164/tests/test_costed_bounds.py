"""V161 policy, budgets, retained direct tasks, source binding regression."""
import json,random,unittest
from pathlib import Path
from psolve import costed_bounds as C,recursive_bounds as D,bound_composition as B,resumable_optimization as O
from v157_experiment import runtime
from v156_stress import source
ROOT=Path('runs/v161_development')
def read(n):return json.loads((ROOT/(n+'.json')).read_text())
class CostTests(unittest.TestCase):
    def test_symbolic_arithmetic_scores(self):
        r=runtime();rows=((0,5,9,12),(1,4,4,13),(-1,1,10,16))
        task,i=C.choose(r,rows);self.assertEqual(i,1)
        self.assertIn(task,r.pop.records);self.assertEqual(r.pop.records[task].status,'done')
        with self.assertRaises(ValueError):C.choose(r,((1,2,0,3),))
        with self.assertRaises(ValueError):C.choose(r,((1,2,2,3),(1,3,5,4)))
    def test_meter_counts_both_construction_and_verification(self):
        self.assertEqual(C.metrics({'search_nodes':2,'table_entries':4,'assignments':6},{'replay_nodes':2,'replay_entries':4,'recheck_assignments':6}),148)
        with self.assertRaises(ValueError):C.Cost(node_weight=0)
    def test_zero_work_no_table(self):
        c=C.Controller(runtime(),D.Budget(),C.Cost(0))
        self.assertIsNone(D.drain(c.solve(tuple(range(4)),(3,))))
        self.assertEqual(c.paid(),0)
        tid,name=D.drain(c.solve(tuple(range(13)),(3,)))
        self.assertEqual(c.nodes[name]['result']['upper'],13);self.assertEqual(c.paid(),0)
    def test_table_construction_and_recheck_reservation(self):
        c=C.Controller(runtime(),D.Budget(),C.Cost(31))
        self.assertIsNone(D.drain(c.solve(tuple(range(4)),(3,))))
        c=C.Controller(runtime(),D.Budget(),C.Cost(32))
        job=D.drain(c.solve(tuple(range(4)),(3,)));self.assertEqual(c.paid(),32)
        self.assertEqual(c.verifier.memo[job[1]][1],3)
    def test_direct_action_retains_frontier(self):
        rng=random.Random(28);n=30;es=B.normalized(n,((1<<i)|(1<<j) for i in range(n) for j in range(i+1,n) if rng.random()<.25))
        c=C.Controller(runtime(),D.Budget(search_nodes=40,table_entries=0),C.Cost(40*64,pilot_nodes=4))
        job=D.drain(c.solve(tuple(range(n)),es,40));q=c.nodes[job[1]]['result']
        self.assertEqual(q,O.MaximumSession(n,es,32,0).advance(40))
        tasks=[e['task'] for e in c.events if e['event']=='worker'];self.assertEqual(len(set(tasks)),1)
        self.assertLessEqual(c.paid(),40*64)
    def test_feedback_calibration_not_proof(self):
        c=C.Controller(runtime(),D.Budget(),C.Cost(10000));es=(3,6,12)
        u0,_=c.predict(4,es)
        c.observed(4,1,3,32);u1,_=c.predict(4,es)
        self.assertGreaterEqual(u1,u0);self.assertFalse(c.nodes)
    def test_source_defer_before_probing(self):
        c=C.Controller(runtime(),D.Budget(),C.Cost(0))
        self.assertIsNone(D.drain(c.source(source(),{'N':2})))
        self.assertEqual(c.usage['assignments'],0)
        self.assertEqual(c.decisions[-1]['chosen'],-2)
    def test_budgeted_cold_source_exploration(self):
        c=C.Controller(runtime(),D.Budget(search_nodes=0),C.Cost(10000))
        cert=D.drain(c.source(source(),{'N':2}))
        self.assertIsNotNone(cert);self.assertLessEqual(c.bound.root_upper,9)
        self.assertTrue(any(e['event']=='cold_source_exploration' for e in c.events))
        self.assertLessEqual(c.paid(),10000)
    def test_recorded_cost_and_bound_safety(self):
        for label in ('cap4','unstructured','heldout','coupled_cycles'):
            z=read(label);s=z['stats'];self.assertLessEqual(s['paid'],s['cost']['work_cap'])
            self.assertEqual(s['paid'],C.metrics(s['usage'],s['verification'],s['cost']['node_weight']))
            self.assertEqual(z['result']['upper'],D.Verifier().check(z['root'],z['nodes']) if label=='coupled_cycles' else z['nodes'][z['root']]['result']['upper'])
        z=read('cap5_result')
        if z.get('status')!='deferred':self.assertLessEqual(z['lower'],z['upper'])
if __name__=='__main__':unittest.main()
