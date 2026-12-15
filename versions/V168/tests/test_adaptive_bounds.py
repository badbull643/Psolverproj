"""V159 budget and proof boundary regressions."""
import copy,json,unittest
from pathlib import Path
from psolve import adaptive_bounds as A,bound_composition as B,terms as T
from v157_experiment import runtime
from v156_stress import source

ROOT=Path('runs/v159_development')
def read(n):return json.loads((ROOT/(n+'.json')).read_text())
class AdaptiveTests(unittest.TestCase):
    def test_budget_validation(self):
        for kw in ({'table_entries':-1},{'search_nodes':100001},{'candidate_cap':0},{'quantum':0},{'assignments':True}):
            with self.assertRaises(ValueError):A.Budget(**kw)
    def test_symbolic_selection_and_exact_named_reuse(self):
        c=A.Catalog(runtime());es=(3,6,12,24,17);g=tuple(range(5))
        a=A.Acquisition(c,g,es,budget=A.Budget(search_nodes=0))
        z=a.run();self.assertEqual(a.bound().root_upper,2)
        self.assertGreater(z['usage']['new_proofs'],0)
        self.assertTrue(any(x['event']=='dispatch' and x['selection_task'] in c.pop.records for x in z['history']))
        before=len(c.tasks)
        # Renaming values leaves positional conflict identity unchanged.
        b=A.Acquisition(c,tuple('abcde'),es,budget=A.Budget(table_entries=0,search_nodes=0))
        r=b.run();self.assertEqual(b.bound().root_upper,2)
        self.assertEqual(len(c.tasks),before);self.assertEqual(r['usage'].get('table_entries',0),0)
        foreign=A.Acquisition(c,tuple('abcde'),(3,),budget=A.Budget(table_entries=0,search_nodes=0))
        foreign.run();self.assertIsNone(foreign.bound())
    def test_no_budget_no_fabricated_evidence(self):
        a=A.Acquisition(A.Catalog(runtime()),tuple(range(5)),(3,6,12,24,17),
                        budget=A.Budget(table_entries=0,search_nodes=0))
        z=a.run();self.assertIsNone(a.bound());self.assertEqual(z['root_upper'],5)
        self.assertFalse(a.certificates)
    def test_restricted_assignment_cap(self):
        t=source();p={'N':2};g=B.source_ground(t,p)
        a=A.Acquisition(A.Catalog(runtime()),g,source=t,parameters=p,budget=A.Budget(assignments=0))
        z=a.run();self.assertIsNone(a.bound());self.assertEqual(z['usage'].get('assignments',0),0)
        self.assertIn('probe_cutoff',[x['event'] for x in z['history']])
    def test_cold_resume_exact_proof_not_before_completion(self):
        z=read('cap4_cold_acquisition');first=z['phases'][0];final=z['history']
        self.assertEqual(first['usage']['search_nodes'],32768)
        self.assertEqual(first['best']['search'],81)
        jobs=[x for x in final if x['event']=='dispatch' and x['size']>12]
        self.assertEqual(len({x['task'] for x in jobs}),1)
        self.assertEqual(jobs[-1]['phase'],'done');self.assertEqual(jobs[-1]['spent'],75847)
        self.assertEqual(z['best']['search'],27)
        self.assertEqual(z['usage']['search_nodes'],z['acquisition_replay_nodes'])
        self.assertEqual(z['usage']['search_nodes'],z['usage']['promotion_replay_nodes'])
        p=next(iter(read('cap4_cold_search_cert')['proofs'].values()))
        self.assertEqual(B.verify_search_proof(p),9)
        q=copy.deepcopy(p);q['result']['upper']=8
        with self.assertRaises(ValueError):B.verify_search_proof(q)
    def test_warm_source_uses_exact_proof_no_new_nodes(self):
        z=read('cap5_warm_acquisition');w=read('cap5_result')
        self.assertEqual(z['usage'].get('search_nodes',0),0)
        self.assertLessEqual(z['usage']['assignments'],600000)
        self.assertEqual(w['upper'],81);self.assertFalse(w['global_projection'])
        p=next(iter(read('cap5_warm_search_cert')['proofs'].values()))
        self.assertEqual(p,next(iter(read('cap4_cold_search_cert')['proofs'].values())))
    def test_controls(self):
        for label in ('cycle','cube'):
            c=read(label+'_control');a=read(label+'_adaptive')['stages'][-1]
            self.assertEqual(a['upper'],c['truth'])
            self.assertLessEqual(c['adaptive_entries'],c['fixed_entries'])
if __name__=='__main__':unittest.main()
