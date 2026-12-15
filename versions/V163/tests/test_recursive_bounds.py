"""Proof-DAG soundness, cache boundaries, bounded search and real dependencies."""
import copy,json,random,unittest
from pathlib import Path
from psolve import recursive_bounds as D,bound_composition as B,resumable_optimization as O,terms as T
from v157_experiment import runtime
from v156_stress import source

ROOT=Path('runs/v160_development')
def read(n):return json.loads((ROOT/(n+'.json')).read_text())
def cover(n,es,cs,u):
    return D.named(dict(kind='recursive_local_v1',size=n,edges=list(B.normalized(n,es)),covers=D.rows_data(cs),limit=0,result={'upper':u}))
class RecursiveTests(unittest.TestCase):
    def test_mixed_partial_cover_exhaustive(self):
        es=(3,12);leaf=B.local_pattern(2,(3,));name=leaf['name']
        cs=((1,(((0,1),1,name),((2,3),1,''))),)
        p=cover(4,es,cs,3);nodes={name:leaf,p['name']:p};v=D.Verifier()
        self.assertEqual(v.check(p['name'],nodes),3)
        b=v.compile(4,lambda vs:B.induced(vs,es),D.binding(4,es),p['covers'],nodes,True)
        for m in range(16):
            exact=max(i.bit_count() for i in range(16) if i&m==i and not any(i&e==e for e in es))
            self.assertGreaterEqual(b.upper(m),exact)
    def test_cache_checks_table_content_on_every_use(self):
        leaf=B.local_pattern(2,(3,));name=leaf['name'];p=cover(4,(3,12),((1,(((0,1),1,name),((2,3),1,name))),),2)
        nodes={name:leaf,p['name']:p};v=D.Verifier()
        self.assertEqual(v.check(p['name'],nodes),2);self.assertEqual(v.check(p['name'],nodes),2)
        self.assertEqual(v.usage['replay_entries'],4)
        bad=copy.deepcopy(nodes);bad[name]['table'][-1]=0
        with self.assertRaisesRegex(ValueError,'cached proof content mismatch'):v.check(p['name'],bad)
        with self.assertRaises(ValueError):D.Verifier().check(p['name'],bad)
    def test_foreign_child_and_non_descending_block(self):
        leaf=B.local_pattern(2,(3,));name=leaf['name']
        p=cover(4,(3,),((1,(((0,1),1,name),((2,3),1,name))),),2)
        with self.assertRaisesRegex(ValueError,'foreign induced relation'):D.Verifier().check(p['name'],{name:leaf,p['name']:p})
        p=cover(2,(3,),((1,(((0,1),1,name),)),),1)
        with self.assertRaisesRegex(ValueError,'non-descending'):D.Verifier().check(p['name'],{name:leaf,p['name']:p})
    def test_partial_search_is_replay_checked_not_exact(self):
        rng=random.Random(81)
        for trial in range(30):
            es=B.normalized(14,{(1<<i)|(1<<j) for i in range(14) for j in range(i+1,14) if rng.random()<.38})
            z=O.MaximumSession(14,es).advance(1)
            if not z['proved_relaxation']:break
        self.assertFalse(z['proved_relaxation'])
        p=D.named(dict(kind='recursive_local_v1',size=14,edges=list(es),covers=[],limit=1,result=z))
        self.assertEqual(D.Verifier().check(p['name'],{p['name']:p}),z['upper'])
        bad=copy.deepcopy(p);bad['result']['upper']-=1;bad=D.named({k:v for k,v in bad.items() if k!='name'})
        with self.assertRaisesRegex(ValueError,'snapshot did not replay'):D.Verifier().check(bad['name'],{bad['name']:bad})
    def test_budget_exhaustion_is_not_false_proof(self):
        c=D.Controller(runtime(),D.Budget(table_entries=0,search_nodes=0))
        self.assertIsNone(D.drain(c.solve(tuple(range(2)),(3,))))
        _,name=D.drain(c.solve(tuple(range(13)),(3,)))
        self.assertEqual(c.nodes[name]['result']['upper'],13)
        self.assertEqual(c.usage['search_nodes'],0);self.assertEqual(c.usage['table_entries'],0)
    def test_source_binding_and_cache(self):
        t=source();p={'N':2};c=D.Controller(runtime(),D.Budget(search_nodes=0,assignments=10000))
        cert=D.drain(c.source(t,p));v=D.Verifier()
        b=v.verify_source(t,p,cert)
        self.assertLessEqual(b.root_upper,9)
        before=dict(v.usage);self.assertEqual(v.verify_source(t,p,cert).root_upper,b.root_upper)
        self.assertEqual(before['recheck_assignments'],v.usage['recheck_assignments'])
        with self.assertRaisesRegex(ValueError,'foreign source'):v.verify_source(t,{'N':3},cert)
        extra=B.local_pattern(2,());bad=copy.deepcopy(cert);bad['nodes'][extra['name']]=extra
        with self.assertRaisesRegex(ValueError,'unused proof'):v.verify_source(t,p,bad)
    def test_recorded_recursive_pause_and_warm_reuse(self):
        a=read('cap4_result');p=read('cold_pause')['event'];z=read('cap5_result');cert=read('cap5_certificate')
        workers=[e for e in a['stats']['events'] if e['event']=='worker' and e['size']==27]
        self.assertTrue(workers and all(e['task']==p['task'] for e in workers))
        self.assertTrue(workers[0]['dependencies'])
        self.assertEqual(workers[-1]['status'],'done')
        self.assertEqual(a['stats']['usage']['table_entries'],512)
        self.assertEqual(a['result']['upper'],27)
        self.assertEqual(z['work_delta'].get('search_nodes',0),0)
        self.assertEqual(z['verification_delta'].get('replay_nodes',0),0)
        self.assertIn(81,{q['size'] for q in cert['nodes'].values()})
        self.assertEqual(z['upper'],81);self.assertFalse(z['global_projection'])
    def test_budget_validation(self):
        for kw in ({'table_entries':-1},{'max_local':129},{'assignments':True},{'quantum':0}):
            with self.assertRaises(ValueError):D.Budget(**kw)
if __name__=='__main__':unittest.main()
